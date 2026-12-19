--!strict
-- The large wheel loader's cab script, the item's [scripts] cab: what is seen from the driver's seat and nowhere else.
-- cab(dt, fresh) runs once a tick, after render(dt), only on a game whose eye is in this loader's cab. It runs in a Luau
-- state of its own; `fresh` is true on its first tick after the eye was elsewhere, when what it eased is stale.
--
-- The steering wheel turns with the articulation, the three servo levers show the arm's, the bucket's and the attachment
-- lever's as the hand works them, the pedals the throttle and the brake, and the needles the revs and the speed: the
-- game's large loader's cab (Loader::postStep and its draw), every figure its [cab]'s, read from [tune] each tick. Where
-- this game drives the loader, machine.hands() gives the hands, and a lever shows what the hand asks even while the grade
-- hold drives the arm. Where it does not (a take played back, a seat the host has not handed over), there are no hands,
-- and as the game's loader's copy does, the arm's and the bucket's levers follow their rams' strokes' rates over the
-- rams' full rates, the attachment lever stands home, and the pedals stand where this game's hands last left them.
-- The seat rides its spring by the item's [[seat]] spring and the driver's right hand crosses the levers by its
-- [[driver]] levers; neither is this script's.

local wheel = machine.part("cab_wheel")
local levers = {machine.part("cab_lever_lift"), machine.part("cab_lever_tilt"), machine.part("cab_lever_aux")}
local throttle = machine.part("cab_pedal_throttle")
local brake = machine.part("cab_pedal_brake")
local revs = machine.part("cab_needle_rev")
local speedo = machine.part("cab_needle_speed")
local rams = {machine.ram("lift_ram"), machine.ram("tilt_ram")}
-- A ram's full rate under this, degrees a second, is read as this (0.05 rad/s), as the game's copy divides.
local RATE_FLOOR = 2.8648

-- Kept between ticks.
local shown = {0, 0, 0}
local asked = {0, 0}
local pedals = {0, 0}
local gauges = {0, 0}
-- Each ram's stroke last tick, nil where none is kept: a copy's lever rate starts again, as the game's copy's does on a
-- tick whose stream held its last sample and the tick after.
local was: {number?} = {nil, nil}

local function ease(from: number, to: number, k: number): number
	return from + (to - from) * k
end

function cab(dt: number, fresh: boolean)
	local k = if fresh then 1 else 1 - math.exp(-dt / tune.lever_s)
	local kGauge = if fresh then 1 else 1 - math.exp(-dt / tune.gauge_s)
	local held = machine.stream_held()
	local rates = {0, 0}
	for j = 1, 2 do
		local stroke = rams[j]:stroke()
		local before = was[j]
		if held then
			was[j] = nil
		else
			if before and not fresh then
				rates[j] = (stroke - before) / dt
			end
			was[j] = stroke
		end
	end
	local want
	local hands = machine.hands()
	if hands then
		want = {hands:lever("lift"), hands:lever("tilt"), hands:lever("slew")}
		asked[1] = math.abs(machine.throttle())
		asked[2] = hands:brake()
	else
		want = {rates[1] / math.max(RATE_FLOOR, rams[1]:rate()), rates[2] / math.max(RATE_FLOOR, rams[2]:rate()), 0}
	end
	for j = 1, 3 do
		shown[j] = ease(shown[j], math.clamp(want[j], -1, 1), k)
	end
	for j = 1, 2 do
		pedals[j] = ease(pedals[j], math.clamp(asked[j], 0, 1), k)
	end
	gauges[1] = ease(gauges[1], math.clamp(machine.rpm() / math.max(1, tune.rev_full), 0, 1), kGauge)
	gauges[2] = ease(gauges[2], math.clamp(math.abs(machine.forward_speed()) * 3.6 / math.max(1, tune.speed_full_kmh), 0, 1), kGauge)
	-- Clockwise from the seat for a turn to the right, about the column pointing at the driver.
	wheel:turn(-machine.joint("hitch.steer") * tune.wheel_ratio)
	-- Back for a raise and a curl.
	for j = 1, 3 do
		levers[j]:turn(-shown[j] * tune.lever_deg)
	end
	throttle:turn(pedals[1] * tune.pedal_deg)
	brake:turn(pedals[2] * tune.pedal_deg)
	revs:turn(gauges[1] * tune.gauge_sweep_deg)
	speedo:turn(gauges[2] * tune.gauge_sweep_deg)
end
