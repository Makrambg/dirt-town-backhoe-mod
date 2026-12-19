local lift = machine.ram("ram_loader_lift")
local level = machine.axis("loader_tilt.level")
local loaderRams = {
    lift,
    machine.ram("ram_loader_tilt"),
}
local backhoeRams = {
    machine.ram("ram_backhoe_boom"),
    machine.ram("ram_backhoe_swing"),
    machine.ram("ram_backhoe_stick"),
    machine.ram("ram_dipper_extension"),
    machine.ram("ram_backhoe_bucket"),
}
local loaderControls = { "loader_lift_ctl", "loader_tilt_ctl" }
local backhoeControls = {
    "boom_pitch_ctl", "boom_swing_ctl", "stick_ctl", "extension_ctl", "bucket_ctl",
}
local lastMode = nil
local waitingForCenter = true
local centerTolerance = 0.08

local function stopRams(rams)
    for _, ram in ipairs(rams) do
        ram:ask(0)
    end
end

local function controlsCentered(controls)
    for _, name in ipairs(controls) do
        if math.abs(machine.lever(name)) > centerTolerance then
            return false
        end
    end
    return true
end

local function routeTools()
    if not machine.occupied() or not machine.running() then
        lastMode = nil
        waitingForCenter = true
        stopRams(loaderRams)
        stopRams(backhoeRams)
        return
    end

    local backhoe = machine.lever("backhoe_mode") > 0
    if backhoe ~= lastMode then
        lastMode = backhoe
        waitingForCenter = true
        machine.toast(if backhoe then "Backhoe mode" else "Loader mode")
    end

    local active = if backhoe then backhoeRams else loaderRams
    local inactive = if backhoe then loaderRams else backhoeRams
    local vertical = machine.lever("tool_vertical")
    local horizontal = machine.lever("tool_horizontal")
    local verticalCentered = math.abs(vertical) <= centerTolerance
    local horizontalCentered = math.abs(horizontal) <= centerTolerance

    stopRams(inactive)
    if waitingForCenter then
        stopRams(active)
        local controls = if backhoe then backhoeControls else loaderControls
        waitingForCenter = not (verticalCentered and horizontalCentered and controlsCentered(controls))
        return
    end

    -- With a centered shared axis, the ram follows its dedicated control.
    if not verticalCentered then
        active[1]:ask(vertical)
    end
    if not horizontalCentered then
        active[2]:ask(horizontal)
    end
end

local speedHudDriver = nil
local speedHudTimer = 0

local function speedReadout()
    return string.format("%.1f km/h %d RPM pedal %d%% load %d%% cut %.1fkN",
        machine.speed() * 3.6, math.round(machine.rpm()),
        math.round(machine.lever("throttle") * 100),
        math.round(machine.drive_load() * 100), machine.cut_force() / 1000)
end

function step(dt: number)
    routeTools()
    level:set(lift:command())
    if machine.pressed("speed_readout") then
        local driver = if loader and loader.show and loader.controlled then loader.controlled() else nil
        if not driver then
            machine.toast(speedReadout())
        elseif speedHudDriver then
            speedHudDriver = nil
            loader.show("jcb_3cx_speed", nil)
        else
            speedHudDriver = driver
            speedHudTimer = 0
        end
    end
    if speedHudDriver then
        if not machine.occupied() or loader.controlled() ~= speedHudDriver then
            speedHudDriver = nil
            loader.show("jcb_3cx_speed", nil)
        else
            speedHudTimer -= dt
            if speedHudTimer <= 0 then
                loader.show("jcb_3cx_speed", speedReadout(), 0.3)
                speedHudTimer = 0.1
            end
        end
    end
end
