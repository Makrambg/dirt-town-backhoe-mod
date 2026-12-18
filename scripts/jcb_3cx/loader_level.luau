local lift = machine.ram("ram_loader_lift")
local level = machine.axis("loader_tilt.level")

function step(dt: number)
    level:set(lift:command())
end
