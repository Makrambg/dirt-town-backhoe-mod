local sideshift = machine.ram("ram_sideshift")
local sideshiftNeedsNeutral = true

local function routeSideshift()
    local request = machine.lever("sideshift_ctl")
    local permitted = machine.occupied() and machine.running()
        and machine.lever("backhoe_mode") > 0 and not waitingForCenter
        and machine.speed() <= 0.1 and math.abs(machine.lever("throttle")) <= centerTolerance

    if not permitted then
        sideshiftNeedsNeutral = true
    elseif math.abs(request) <= centerTolerance then
        sideshiftNeedsNeutral = false
    end

    local active = permitted and not sideshiftNeedsNeutral and math.abs(request) > centerTolerance
    sideshift:ask(if active then request else 0)
end
