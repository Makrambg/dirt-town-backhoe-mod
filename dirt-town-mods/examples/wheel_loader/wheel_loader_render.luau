--!strict
-- The large wheel loader's render script, the item's [scripts] render: what is heard of it from anywhere. render(dt) runs
-- once a tick on every game that has the loader, its driver's and every watching game's, after the physics, in a Luau
-- state of its own that reads none of the step script's variables. It reads only what every game has, so every game
-- hears the same loader.
--
-- The mixer plays the loader's voices, its engine, relief, boom loops, bucket, parking brake, tyres and horn, from the
-- item's voice rows. What is this loader's own is told it here, as the game's large loader tells its mixer: how hard the
-- engine is heard to work, the drive's load and what the pinned bucket cuts; when the bucket clonks, the boom's rate
-- jerking, and when it wiggles, the tilt's; and the chassis landing while it stands. Whether a bucket is pinned is the
-- mixer's: it hears the klonk's hits and wiggles only of a pinned bucket, as the game's loader's. Every figure is read
-- from [tune] each tick, so the tuning shelf's sliders take at once.

local engine = machine.voice("engine_voice")
local klonk = machine.voice("klonk")

-- The boom and the tilt as the game's loader reads them: the lift's angle and the bracket's attitude in the front
-- half's frame, each joint's own on this game where it drives the loader and its owner's streamed angle, the ram's
-- stroke, where it watches.
local RAMS = {machine.ram("lift_ram"), machine.ram("tilt_ram")}
local JOINTS = {"lift", "bracket_mount.curl"}
-- The halves' and the arm's weight, which the cut is heard against on the tyres' grip.
local WEIGHT = (machine.body("rear"):mass() + machine.body("front"):mass() + machine.body("arm"):mass()) * 9.81
-- Under way faster than this, m/s, a landing is no klonk (the mixer's 0.5).
local STANDING = 0.5
-- A full lever's rate under this, degrees a second, is read as this (0.05 rad/s).
local RATE_FLOOR = 2.8647889757

-- Each joint's angle last tick and its last four rates, newest first: a jerk is the rate's change over three ticks.
local seen = {false, false}
local was = {0, 0}
local rates = {{0, 0, 0, 0}, {0, 0, 0, 0}}

local function share(x: number, from: number, hard: number): number
	return math.clamp((x - from) / math.max(0.01, hard - from), 0, 1)
end

function render(dt: number)
	-- Each joint's rate a tick off its angle, and its jerk over its full lever's rate, a start as much as a stop. A
	-- watching game whose stream held this tick starts the rates again and hears no jerk, as the game's copy does.
	local held = machine.stream_held()
	local copy = machine.is_copy()
	local jerks = {0, 0}
	for i = 1, 2 do
		local r = rates[i]
		if held then
			r[1], r[2], r[3], r[4] = 0, 0, 0, 0
			seen[i] = false
			was[i] = 0
		else
			local at = if copy then RAMS[i]:stroke() else machine.joint(JOINTS[i])
			r[4], r[3], r[2] = r[3], r[2], r[1]
			r[1] = if seen[i] then (at - was[i]) / dt else 0
			was[i], seen[i] = at, true
			jerks[i] = math.abs(r[1] - r[4]) / math.max(RATE_FLOOR, RAMS[i]:rate())
		end
	end
	-- The boom's jerk clonks the bucket and the tilt's wiggles it; the mixer plays the stronger of a frame's.
	if jerks[1] >= tune.klonk_from then
		klonk:hit(share(jerks[1], tune.klonk_from, tune.klonk_hard))
	end
	if jerks[2] >= tune.klonk_from then
		klonk:wiggle(share(jerks[2], tune.klonk_from, tune.klonk_hard))
	end
	-- The chassis coming down on its tyres while it stands: the bucket's clonk, which the mixer follows with its rattle
	-- on the bounce.
	for _, e in machine.impacts() do
		if e.kind == "landing" and e.speed >= tune.land_from and math.abs(machine.forward_speed()) <= STANDING then
			klonk:land(share(e.speed, tune.land_from, tune.land_hard))
		end
	end
	-- The engine labours with the drive and with what the pinned bucket cuts, over the loader's weight on the tyres'
	-- grip: a heavy cut is heard even standing. A watching game hears it at none, as the game's copy, whose treads push
	-- nothing and whose bucket meets no ground, is heard.
	engine:load(if copy then 0 else math.clamp(machine.drive_load() + machine.cut_force() / math.max(1, WEIGHT * tune.cut_grip), 0, 1))
end
