--!strict
-- The flatbed truck's cab script, the item's [scripts] cab: what is seen from the driver's seat and nowhere else.
-- cab(dt, fresh) runs once a tick, after render(dt), only on a game whose eye is in this truck's cab. It runs in a Luau
-- state of its own; `fresh` is true on its first tick after the eye was elsewhere, when what it eased is stale.
--
-- The pedals show the throttle and the brake, and the needles the revs and the speed: the game's truck's cab
-- (Truck::postStep and Truck::draws), every figure its [cab]'s, read from [tune] each tick. The steering wheel is the
-- driver's rim's, turned with the hands on it on every game. Where this game drives the truck, machine.hands() gives the
-- hands. Where it does not (a passenger's, a take played back, a seat the host has not handed over), there are no hands,
-- and the pedals stand where this game's hands last left them.

local accel = machine.part("cab_pedal_throttle")
local brake = machine.part("cab_pedal_brake")
local revs = machine.part("cab_needle_rev")
local speedo = machine.part("cab_needle_speed")

local asked = {0, 0}
local pedals = {0, 0}
local gauges = {0, 0}

local function ease(from: number, to: number, k: number): number
	return from + (to - from) * k
end

function cab(dt: number, fresh: boolean)
	local k = if fresh then 1 else 1 - math.exp(-dt / tune.lever_s)
	local kGauge = if fresh then 1 else 1 - math.exp(-dt / tune.gauge_s)
	local hands = machine.hands()
	if hands then
		asked[1] = math.abs(hands:lever("throttle"))
		asked[2] = hands:brake()
	end
	for j = 1, 2 do
		pedals[j] = ease(pedals[j], math.clamp(asked[j], 0, 1), k)
	end
	gauges[1] = ease(gauges[1], math.clamp(machine.rpm() / math.max(1, tune.rev_full), 0, 1), kGauge)
	gauges[2] = ease(gauges[2], math.clamp(math.abs(machine.forward_speed()) * 3.6 / math.max(1, tune.speed_full_kmh), 0, 1), kGauge)
	accel:turn(pedals[1] * tune.pedal_deg)
	brake:turn(pedals[2] * tune.pedal_deg)
	revs:turn(gauges[1] * tune.gauge_sweep_deg)
	speedo:turn(gauges[2] * tune.gauge_sweep_deg)
end
