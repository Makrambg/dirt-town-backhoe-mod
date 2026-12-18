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

function render(dt)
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
