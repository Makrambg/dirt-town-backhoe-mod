--!strict
-- The crawler excavator's render script, the item's [scripts] render: what is heard of it from anywhere. render(dt) runs
-- once a tick on every game that has the excavator, its driver's and every watching game's, after the physics, in a Luau
-- state of its own. It reads only what every game has, so every game hears the same excavator.
--
-- The mixer plays the excavator's voices, its engine, relief, tracks, klonks and horn, from the item's voice rows. What
-- is this excavator's own is told it here, as the game's excavator tells its mixer: how hard the engine is heard to work,
-- the drive's load and what the pinned bucket cuts; when the arm klonks on its pins, a ram of the boom, the stick, the
-- bucket or the thumb stopping or turning back, the bucket wiggled at each turn, or the chassis landing while it stands.
-- Another machine banging the boom, the stick or the thumb is the mixer's own to hear, off the [[klonk]] row's bangs.
-- Every figure is read from [tune] each tick, so the tuning shelf's sliders take at once.

local klonk = machine.voice("klonk")
local engine = machine.voice("engine_voice")

-- The rams the klonk listens to, as Excavator::postStep reads them, the bucket's third.
local RAMS = {machine.ram("boom_ram"), machine.ram("stick_ram"), machine.ram("bucket_ram"), machine.ram("thumb_ram")}
-- Each ram's two stops, the strokes read within them: the game's copy holds its rams' strokes inside their stops, and a
-- streamed angle a hair past a stop would otherwise swing back and turn the bucket's ring.
local LO, HI = {}, {}
for i, ram in RAMS do
	LO[i], HI[i] = ram:range()
end
local BUCKET = 3
-- Under way faster than this, m/s, a landing is the tracks' and not a klonk (the mixer's 0.5).
local STANDING = 0.5
-- A full lever's rate under this, degrees a second, is read as this (0.05 rad/s).
local RATE_FLOOR = 2.8647889757
-- A wiggle's turn finds the fastest the bucket went the old way within this, seconds, of up to TURN_N ticks
-- (TurnRing::kTurnS and kN), and a rate within this share of its full lever's rate of nought keeps the last way it moved
-- and is rest of no way to a stop, so a watching game's ram at its stop, its rate the streamed angles' noise, starts off it
-- rather than turning back (TickRate::stopped's rest).
local TURN_S = 0.4
local TURN_N = 24
local STILL = 0.02

-- Each ram's stroke last tick and its last four rates, newest first: a stop is the rate lost over three ticks.
local seen = {false, false, false, false}
local was = {0, 0, 0, 0}
local rates = {{0, 0, 0, 0}, {0, 0, 0, 0}, {0, 0, 0, 0}, {0, 0, 0, 0}}
-- The bucket's rates over the last TURN_N ticks, the next one's place and the way it last moved.
local turnRates = table.create(TURN_N, 0)
local turnAt = 0
local turnSign = 0

local function share(x: number, from: number, hard: number): number
	return math.clamp((x - from) / math.max(0.01, hard - from), 0, 1)
end

-- On the tick the bucket's rate changes way, the fastest it went the old way within TURN_S, else 0.
local function turned(rate: number, still: number, dt: number): number
	local n = math.min(TURN_N, math.max(1, math.round(TURN_S / dt)))
	local s = if rate > still then 1 elseif rate < -still then -1 else 0
	local turn = 0
	if s ~= 0 and s == -turnSign then
		for i = 1, n do
			turn = math.max(turn, turnRates[(turnAt - i) % TURN_N + 1] * turnSign)
		end
	end
	if s ~= 0 then
		turnSign = s
	end
	turnRates[turnAt + 1] = rate
	turnAt = (turnAt + 1) % TURN_N
	return turn
end

function render(dt: number)
	-- Each ram's rate a tick off its stroke, and the hardest stop among them over its full lever's rate: a stop rings
	-- the arm on its pins, a start does not, a rate within STILL of its full rate being rest. A watching game whose stream held this tick starts the rates again, so the
	-- next sample's jump is not heard as a stop.
	local held = machine.stream_held()
	local stop = 0
	for i, ram in RAMS do
		local r = rates[i]
		if held then
			r[1], r[2], r[3], r[4] = 0, 0, 0, 0
			seen[i] = false
			was[i] = 0
		else
			local at = math.clamp(ram:stroke(), LO[i], HI[i])
			r[4], r[3], r[2] = r[3], r[2], r[1]
			r[1] = if seen[i] then (at - was[i]) / dt else 0
			was[i], seen[i] = at, true
			local full = math.max(RATE_FLOOR, ram:rate())
			local rest = STILL * full
			local now = if math.abs(r[1]) > rest then r[1] else 0
			local before = if math.abs(r[4]) > rest then r[4] else 0
			local slowed = math.abs(now) < math.abs(before) or now * before < 0
			if slowed then
				stop = math.max(stop, math.abs(r[1] - r[4]) / full)
			end
		end
	end
	-- A wiggled bucket klonks at each turn, by the fastest it went the old way, over its full lever's rate.
	local full = math.max(RATE_FLOOR, RAMS[BUCKET]:rate())
	stop = math.max(stop, turned(rates[BUCKET][1], STILL * full, dt) / full)
	if stop >= tune.klonk_from then
		klonk:hit(share(stop, tune.klonk_from, tune.klonk_hard))
	end
	-- The chassis coming down on its tracks while it stands, its own klonk, which the mixer follows with the arm's rattle.
	for _, e in machine.impacts() do
		if e.kind == "landing" and e.speed >= tune.land_from and math.abs(machine.forward_speed()) <= STANDING then
			klonk:land(share(e.speed, tune.land_from, tune.land_hard))
		end
	end
	-- The engine labours with the drive and with what the pinned bucket cuts, over the machine's weight on the tracks'
	-- grip, as the game's excavator's mixer hears its `cutForce`.
	local weight = tune.cut_mass * 9.81
	engine:load(math.clamp(machine.drive_load() + machine.cut_force() / math.max(1, weight * tune.cut_grip), 0, 1))
end
