-- Solve the curl linkage entirely relative to the dipper. Its pose depends
-- on bucket curl alone, even at full extension and either swing stop.
local rocker = machine.part("rear_rocker")
local link = machine.part("rear_link")

-- In the rocker pivot's YZ plane, metres. A is the moving rocker pin,
-- B the bucket hinge, and L the vector from the hinge to the bucket lug.
local ay, az = -0.417, -0.193
local by, bz = -0.262, -0.063
local ly, lz = -0.188, 0.252
local dy, dz = by + ly - ay, bz + lz - az
local radius2 = ay*ay + az*az
local length2 = dy*dy + dz*dz

local function turn(y, z, u, v)
    return math.deg(math.atan2(y*v - z*u, y*u + z*v))
end

local engineVoice = machine.voice("diesel_sound")
local hydraulicDemand = 0
local tractionDemand = 0
local engineStrain = 0
local hydraulicJoints = {
    "loader_lift", "loader_tilt.curl", "backhoe_swing", "backhoe_pitch",
    "backhoe_stick_j", "dipper_extension", "backhoe_bucket_j",
    "stabilizer_l_j", "stabilizer_r_j",
}

-- The mixer selects a take by hardness across the shared voice bank.
local stopVoice = machine.voice("steel_stops")
local hydraulicCue = 0.34
local releaseCue = 0.09
local lightLaunchCue = 0.21
local heavyLaunchCue = 0.59
-- Choose each stock clank safely within its take's position in the bank.
local stopCues = {0.70, 0.81, 0.87, 0.935, 1}
local cueTimer = 0
local cueActive = false
local stopPending = false
local launchTimer = 0
local soundedPedal = 0
local chassis = machine.body("chassis")
local sustainedLoad = 0
local workEffort = 0

local function hitStop(index)
    stopVoice:hit(stopCues[index])
    stopPending = true
end

-- Each end is armed only after the joint has moved clear of its stop.
local stops = {
    { name = "loader_lift" },
    { name = "loader_tilt.curl" },
    { name = "backhoe_swing" },
    { name = "backhoe_pitch" },
    { name = "backhoe_stick_j" },
    { name = "dipper_extension" },
    { name = "backhoe_bucket_j" },
}
for _, stop in ipairs(stops) do
    stop.low, stop.high = machine.joint_range(stop.name)
end

local function updateStops()
    for index, stop in ipairs(stops) do
        local position = machine.joint(stop.name)
        local span = stop.high - stop.low
        local fraction = (position - stop.low) / span
        if stop.previous ~= nil then
            local movement = (position - stop.previous) / span
            if fraction > 0.06 then
                stop.lowArmed = true
            end
            if fraction < 0.94 then
                stop.highArmed = true
            end
            if fraction <= 0.008 and movement < -0.00001 and stop.lowArmed then
                hitStop((index - 1) % #stopCues + 1)
                stop.lowArmed = false
            elseif fraction >= 0.992 and movement > 0.00001 and stop.highArmed then
                hitStop((index - 1) % #stopCues + 1)
                stop.highArmed = false
            end
        else
            stop.lowArmed = fraction > 0.06
            stop.highArmed = fraction < 0.94
        end
        stop.previous = position
    end
end

-- Use sustained drive load if the road drive reports no pedal.
local function updatePush(dt, pedal)
    local running = machine.engine() == "running"
    local forward = machine.forward_speed() >= -0.15
    local drive = math.clamp(machine.drive_load(), 0, 1)
    local eligible = running and forward and not machine.braking() and pedal >= -0.06
    local loaded = eligible and math.abs(pedal) <= 0.06 and drive >= 0.70
    sustainedLoad = if loaded then math.min(0.35, sustainedLoad + dt) else 0
    local inferred = math.clamp((sustainedLoad - 0.10) / 0.22, 0, 1)
    local demand = math.max(math.clamp(math.max(0, pedal) / 0.75, 0, 1), inferred)
    local driveShare = math.clamp((drive - 0.25) / 0.75, 0, 1)
    local cut = if machine.joint("loader_lift") <= 18 then machine.cut_force() else 0
    local cutShare = math.clamp(cut / 32000, 0, 1)
    -- A stalled push in loose material can register as little as 2.4 kN.
    -- Full drive gives the recording 12.6 dB, with 5.4 dB left for cutting.
    workEffort = if eligible then demand * driveShare * (0.70 + 0.30 * cutShare) else 0
    -- Suppress hydraulic hits from the first frame of a loaded bite,
    -- including the wait for inferred pedal demand.
    return loaded or (eligible and demand > 0 and driveShare > 0 and (cut > 0 or demand * driveShare > 0.40))
end
local function updateRevCues(dt, pushing)
    dt = math.max(0, dt)
    cueTimer = math.max(0, cueTimer - dt)
    launchTimer = math.max(0, launchTimer - dt)
    local cue = 0
    local running = machine.engine() == "running"
    local rpm = machine.rpm()
    local speed = machine.speed()
    local pedal = machine.throttle()
    local pedalShare = math.abs(pedal)
    local slowRevs = running and rpm < 1500
    local speedShare = math.clamp(speed / 2.5, 0, 1)
    local speedFade = 1 - speedShare * speedShare * (3 - 2 * speedShare)
    local rpmFade = math.clamp((1300 - rpm) / 400, 0, 1)
    local launching = running and not machine.braking() and speedFade > 0 and rpmFade > 0 and pedalShare > 0.06
    if not running or pedalShare <= 0.06 then
        soundedPedal = 0
        launchTimer = 0
    elseif not launching then
        soundedPedal = pedalShare
    else
        soundedPedal = math.min(soundedPedal, pedalShare)
    end
    if slowRevs then
        local hydraulic = machine.pump_load() > 0.08
        for _, joint in ipairs(hydraulicJoints) do
            if math.abs(machine.joint_ask(joint)) > 0.15 then
                hydraulic = true
            end
        end
        if hydraulic and speed < 0.5 then
            cue = hydraulicCue
        end
    end
    if pushing then
        cueActive = false
        soundedPedal = pedalShare
    elseif not stopPending then
        if cue ~= 0 and cueTimer <= 0 then
            stopVoice:hit(cue)
            cueTimer = 0.57
            cueActive = true
        elseif cue == 0 and cueActive then
            if slowRevs and not launching then
                stopVoice:hit(releaseCue)
                cueTimer = 0.35
            end
            cueActive = false
        elseif cue == 0 and launching and launchTimer <= 0
            and (soundedPedal == 0 or pedalShare - soundedPedal >= 0.25)
        then
            stopVoice:hit(if pedalShare < 0.55 then lightLaunchCue else heavyLaunchCue)
            soundedPedal = pedalShare
            launchTimer = 0.45
        end
    end
    stopPending = false
    -- Throttle supplies the launch load immediately; rolling speed and RPM blend it out.
    return if launching then pedalShare * 0.55 * speedFade * rpmFade else 0
end

function render(dt)
    updateStops()
    local pedal = machine.throttle()
    local pushing = updatePush(math.max(0, dt), pedal)
    local climbing = machine.engine() == "running" and pedal >= 0.16
        and not machine.braking() and chassis:forward().y > 0.035
    local launchDemand = updateRevCues(dt, pushing or climbing)
    -- Hydraulic work loads the engine even while the chassis is stationary.
    local target = 0
    local tractionTarget = 0
    if machine.engine() == "running" then
        for _, joint in ipairs(hydraulicJoints) do
            local ask = machine.joint_ask(joint)
            local load = math.clamp(machine.joint_load(joint), 0, 1)
            local demand = math.abs(ask) * load
            if joint == "loader_lift" then
                if ask > 0 then
                    demand = ask * (0.32 + 0.68 * load)
                else
                    demand *= 0.35
                end
            end
            target = math.max(target, demand)
        end

        -- Reverse can register heavy cutting force while backing clear.
        local work = workEffort
        if pedal < -0.06 and not machine.braking() then
            work = math.clamp(machine.drive_load(), 0, 1) * 0.72
        end
        tractionTarget = work + (1 - work) * launchDemand
    end
    local response = if target > hydraulicDemand then 10 else 4
    hydraulicDemand += (target - hydraulicDemand) * (1 - math.exp(-response * math.max(0, dt)))
    local tractionResponse = if tractionTarget > tractionDemand then 10 else 4
    tractionDemand += (tractionTarget - tractionDemand) * (1 - math.exp(-tractionResponse * math.max(0, dt)))
    -- Pedal and resistance drive the audible engine load even at idle RPM.
    -- The cutting force can remain high with the pedal released.
    local strainTarget = 0
    if machine.engine() == "running" and not machine.braking() and machine.forward_speed() >= -0.15 then
        local gradeLoad = if climbing then math.clamp(chassis:forward().y / 0.12, 0, 1) * 0.40 else 0
        strainTarget = math.max(workEffort, gradeLoad)
    end
    local strainResponse = if strainTarget > engineStrain then 8 else 3
    engineStrain += (strainTarget - engineStrain) * (1 - math.exp(-strainResponse * math.max(0, dt)))
    local nativeLoad = math.clamp(math.max(machine.pump_load(), hydraulicDemand, tractionDemand, engineStrain), 0, 1)
    -- Keep the road recordings audible when coasting at higher real revs.
    local road = if machine.engine() == "running" then math.clamp((machine.rpm() - 900) / 500, 0, 1) else 0
    local mix = math.max(nativeLoad, 0.60 * road)
    -- Raise the idle floor while preserving the working-load response.
    if machine.engine() ~= "running" then
        mix = 0
    elseif mix < 0.60 then
        mix = 0.48 + 0.20 * mix
    end
    engineVoice:load(mix)
    -- The four-bar dimensions above refer to the original folded pose.
    local curl = math.rad(math.clamp(machine.joint("backhoe_bucket_j"), -10, 175) + 20)
    local c, s = math.cos(curl), math.sin(curl)
    local y, z = by + c*ly - s*lz, bz + s*ly + c*lz
    local d2 = y*y + z*z
    -- Intersect the pin circles on the outboard side of the stick.
    local along = (radius2 + d2 - length2) / (2*d2)
    local across = math.sqrt(math.max(0, radius2/d2 - along*along))
    local py, pz = along*y - across*z, along*z + across*y
    local angle = turn(ay, az, py, pz)
    rocker:turn(angle)
    link:turn(turn(dy, dz, y - py, z - pz) - angle)
end
