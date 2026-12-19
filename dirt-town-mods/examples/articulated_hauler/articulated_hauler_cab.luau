--!strict
-- The articulated hauler's cab script, the item's [scripts] cab: what is seen from the driver's seat and nowhere else.
-- cab(dt, fresh) runs once a tick, after render(dt), only on a game whose eye is in this hauler's cab. It runs in a Luau
-- state of its own; `fresh` is true on its first tick after the eye was elsewhere, when what it eased is stale.
--
-- The steering wheel turns with the articulation, the dump lever shows the bed's lever, the gear lever stands along its
-- gate at the seat's range, the pedals show the throttle and the brake, and the needles the revs and the speed: the game's
-- hauler's cab (Hauler::draws), every figure its [cab]'s, read from [tune] each tick. Where this game drives the hauler,
-- machine.hands() gives the hands. Where it does not (a take played back, a seat the host has not handed over), there
-- are no hands, and as the game's hauler's copy does, the dump lever follows the bed's tip rate over the ram's full rate,
-- and the gear lever and the pedals stand where this game's hands last left them.

local wheel = machine.part("cab_wheel")
local dump = machine.part("cab_lever_hoist")
local gear = machine.part("cab_lever_gear")
local accel = machine.part("cab_pedal_accel")
local brake = machine.part("cab_pedal_brake")
local revs = machine.part("cab_needle_rev")
local speedo = machine.part("cab_needle_speed")
local tip = machine.ram("tip_ram")
-- A ram's full rate under this, degrees a second, is read as this (0.05 rad/s), as the game's copy divides.
local RATE_FLOOR = 2.8648

-- Kept between ticks.
local lever = 0
-- The gear lever's place along its gate, -1 to 1, its first range to its last; before any hands, at the gate's top,
-- where the game's hauler's copy stands it.
local stroke = 1
local asked = {0, 0}
local pedals = {0, 0}
local gauges = {0, 0}

local function ease(from: number, to: number, k: number): number
	return from + (to - from) * k
end

function cab(dt: number, fresh: boolean)
	local k = if fresh then 1 else 1 - math.exp(-dt / tune.lever_s)
	local kGauge = if fresh then 1 else 1 - math.exp(-dt / tune.gauge_s)
	local want
	local hands = machine.hands()
	if hands then
		want = hands:lever("tip")
		local at, count = hands:range()
		stroke = if count > 1 then -1 + 2 * (at - 1) / (count - 1) else 0
		asked[1] = math.abs(machine.throttle())
		asked[2] = hands:brake()
	else
		want = machine.joint_speed("tip") / math.max(RATE_FLOOR, tip:rate())
	end
	lever = ease(lever, math.clamp(want, -1, 1), k)
	for j = 1, 2 do
		pedals[j] = ease(pedals[j], math.clamp(asked[j], 0, 1), k)
	end
	gauges[1] = ease(gauges[1], math.clamp(machine.rpm() / math.max(1, tune.rev_full), 0, 1), kGauge)
	gauges[2] = ease(gauges[2], math.clamp(math.abs(machine.forward_speed()) * 3.6 / math.max(1, tune.speed_full_kmh), 0, 1), kGauge)
	-- Clockwise from the seat for a turn to the right, about the column pointing away from the driver.
	wheel:turn(machine.joint("hitch.steer") * tune.wheel_ratio)
	-- Back for a raise.
	dump:turn(-lever * tune.lever_deg)
	gear:turn(stroke * tune.gate_deg)
	accel:turn(pedals[1] * tune.pedal_deg)
	brake:turn(pedals[2] * tune.pedal_deg)
	revs:turn(gauges[1] * tune.gauge_sweep_deg)
	speedo:turn(gauges[2] * tune.gauge_sweep_deg)
end
