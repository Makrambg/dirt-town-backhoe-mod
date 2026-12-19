--!strict
-- The large wheel loader's simulation script, the item's [scripts] step: what this loader does with its bracket that is its
-- own and no system of the game's. step(dt) runs once a tick on the game that simulates the loader, before its rams step
-- and before the physics, and never on a watching game. Everything the game does for every machine stays the game's: the
-- rams' hydraulics, the engine, the wheels in the soil and the player's controls.
--
-- What it does, each tick:
--   float: with the seat's Float on, which reads on only while a plow is pinned, the lift lowered at the lever's rate
--   until the plate meets the ground or the arm reaches its stop, and from then the lift ram's valve put in its float
--   position, the game's loader's float valve; a raise of the arm by hand lets the Float switch go;
--   the Z bar: the bracket's `level` turn set to what the lift ram is commanded to this tick, so the bracket holds its
--   attitude in the front half's frame however the arm lifts, and the curl ram's stroke is that attitude. With a plow
--   pinned the class holds the level at the arm's measured angle instead, the plow's own rule.
-- The arm and the curl work by hand with this script stopped; only the float and the levelling go with it, and the
-- bracket then pitches with the arm through a lift. The grade hold goes with it too: its servo, the game's loaders' off
-- the item's [[grade_hold]] row, assumes the attitude this Z bar keeps, so a stopped script lets the hold go.

local lift = machine.ram("lift_ram")
local level = machine.axis("bracket_mount.level")

local LIFT_MIN = lift:range()
-- The ground's answer a step late: the game's loader reads it in its postStep, before the World books the tick's, so on
-- this tick's reading the plow would stop lowering a tick before the loader's.
local cutBefore = 0
-- Whether the plate has met the ground or the arm its stop since Float went on, the game's `plowTouched`: from then the
-- lift is in float and never driven down again until Float goes off, so a bump that lifts the plate does not bring the
-- lowering back.
local touched = false

function step(dt: number)
	local cut = cutBefore
	cutBefore = machine.cut_force()
	-- Any raise of the arm by hand switches float off, as the game's seat drops its Float on a raise of the Arm lever: the
	-- switch's latch is let go for the ticks after, and this tick reads float off already.
	local latched = machine.lever("float") > 0
	local handLift = machine.lever("lift")
	if latched and handLift > 0 then
		machine.release("float")
	end
	local floating = latched and handLift <= 0
	if not floating then
		touched = false
	elseif cut > 0 or machine.joint("lift") <= LIFT_MIN + tune.float_at_stop_deg then
		touched = true
	end
	if floating then
		-- A plow switched to float in the air is driven down at the lever's rate first, so it reaches the ground rather than
		-- dropping onto it.
		if touched then
			lift:float()
		else
			lift:ask(-1)
		end
	end
	level:set(lift:command())
end
