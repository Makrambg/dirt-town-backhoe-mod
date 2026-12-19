--!strict
-- The crawler excavator's cab script, the item's [scripts] cab: what is seen from the driver's seat and nowhere else.
-- cab(dt, fresh) runs once a tick, after render(dt), only on a game whose eye is in this excavator's cab: its driver's
-- in the cab view, a take played back from a cab key. Nowhere else is the inside drawn, so nothing else moves it. It
-- runs in a Luau state of its own that reads none of the render script's variables; `fresh` is true on its first tick
-- after the eye was elsewhere, when what it tracked from tick to tick is stale.
--
-- The two joysticks show the arm, the swing, the boom and the bucket, the rollers on their heads the thumb, the travel
-- levers and their pedals the two belts. Where this game drives the excavator, machine.hands() gives the hands. Where
-- it does not (a take played back, a seat whose ownership the host has not granted yet), there are no hands, and the
-- levers are read off the excavator's own motion, as the game's excavator reads a copy's: the joysticks off the joints'
-- rates over their rams' full rates, the travel levers off the belts' speeds over the top speed of the range it starts
-- in, and the thumbs rest on their rollers. Either way each arm lever lies on the stick this player's own bindings put
-- its control on, the thumb's lever under the thumb of the hand they put it in, and every lever eases to where it is
-- asked. Every figure of the excavator's is read from [tune] each tick, so the tuning shelf's sliders take at once.

local sticks = {machine.part("cab_stick_l"), machine.part("cab_stick_r")}
-- The rollers the driver's hands name, which the item carries with their sticks; the script only rolls them.
local rollers = {machine.part("cab_roller_l"), machine.part("cab_roller_r")}
local travel = {machine.part("cab_travel_l"), machine.part("cab_travel_r")}

-- The four arm levers in the order the game's excavator lays them on its sticks: the arm, the swing, the boom and the
-- bucket, each its control, its joint and its ram. The swing's joint turns for ever, its reading wrapping at half a
-- turn either way.
local CONTROLS = {"arm", "swing", "boom", "bucket"}
local JOINTS = {"stick", "slew", "boom", "bucket"}
local RAMS = {machine.ram("stick_ram"), machine.ram("swing_ram"), machine.ram("boom_ram"), machine.ram("bucket_ram")}
local SWING = 2
-- A ram's full rate under this, degrees a second, is read as this (0.05 rad/s), as the game's copy divides.
local RATE_FLOOR = 2.8648

-- Kept between ticks, made once here so cab allocates nothing a tick.
local seen = {false, false, false, false}
local was = {0, 0, 0, 0}
local rate = {0, 0, 0, 0}
local levers = {0, 0, 0, 0}
local tips = {0, 0, 0, 0}
local shown = {0, 0, 0, 0} -- the sticks' four tips as drawn
local pedals = {0, 0}
local rolls = {0, 0}
local rolled = {0, 0} -- the two thumbs across their rollers as drawn

local function ease(from: number, to: number, k: number): number
	return from + (to - from) * k
end

function cab(dt: number, fresh: boolean)
	-- Back in the cab, everything is shown where it stands at once rather than eased from where the eye left it.
	local k = if fresh then 1 else 1 - math.exp(-dt / tune.lever_s)
	-- The joints' rates a tick off their angles. A stream that held its last sample this tick starts them again, so the
	-- next sample's jump does not flick the stick.
	-- They are kept current while the hands drive too, so a seat that loses its hands shows no flick on its first rates.
	local held = machine.stream_held()
	for i, joint in JOINTS do
		if held then
			rate[i], seen[i] = 0, false
		else
			local at = machine.joint(joint)
			local moved = at - was[i]
			if i == SWING then
				moved = (moved + 180) % 360 - 180
			end
			rate[i] = if seen[i] and not fresh then moved / dt else 0
			was[i], seen[i] = at, true
		end
	end
	local left, right
	rolls[1], rolls[2] = 0, 0
	local hands = machine.hands()
	if hands then
		left, right = hands:travel()
		for j, id in CONTROLS do
			levers[j] = hands:lever(id)
		end
		local hand, sign = machine.roller("thumb")
		if hand then
			rolls[hand] = math.clamp(sign * hands:lever("thumb"), -1, 1)
		end
	else
		local ls, rs = machine.track_speed()
		local top = math.max(0.1, machine.top_speed() * machine.start_range())
		left, right = ls / top, rs / top
		for j, ram in RAMS do
			levers[j] = rate[j] / math.max(RATE_FLOOR, ram:rate())
		end
	end
	-- Each lever on the stick axis this player's bindings put its control on, the levers on one axis summed.
	for j = 1, 4 do
		tips[j] = 0
	end
	for j, id in CONTROLS do
		local axis, sign = machine.stick(id)
		if axis then
			tips[axis] += sign * levers[j]
		end
	end
	for j = 1, 4 do
		shown[j] = ease(shown[j], math.clamp(tips[j], -1, 1), k)
	end
	pedals[1] = ease(pedals[1], math.clamp(left, -1, 1), k)
	pedals[2] = ease(pedals[2], math.clamp(right, -1, 1), k)
	for h = 1, 2 do
		rolled[h] = ease(rolled[h], rolls[h], k)
		rollers[h]:roll(rolled[h])
	end
	sticks[1]:turn(shown[1] * tune.lever_deg, shown[2] * tune.lever_deg)
	sticks[2]:turn(shown[3] * tune.lever_deg, shown[4] * tune.lever_deg)
	travel[1]:turn(pedals[1] * tune.pedal_deg)
	travel[2]:turn(pedals[2] * tune.pedal_deg)
end
