-- isaac_bot: exports the game state to log.txt, one JSON line every few frames.

local mod = RegisterMod("IsaacBot", 1)
local json = require("json")

-- Every line we write starts with this tag, so Python can ignore all other log lines.
local LOG_PREFIX = "[BOT] "

-- Round to whole units: keeps the log small and the numbers easy to read.
local function round(value)
    return math.floor(value + 0.5)
end

-- Same, but keep one decimal -> speed are small, so we need the decimal
local function round1(value)
    return math.floor(value * 10 + 0.5) / 10
end

-- make a list with all enemies in the room
local function build_enemies()
    local enemies = {}
    for _, entity in pairs(Isaac.GetRoomEntities()) do
        -- only enemies that are alive and can take damage
        if entity:IsActiveEnemy(false) and entity:IsVulnerableEnemy() then
            table.insert(enemies, {
                type = entity.Type, -- which enemy it is (number)
                x = round(entity.Position.X),
                y = round(entity.Position.Y),
                vx = round1(entity.Velocity.X),
                vy = round1(entity.Velocity.Y),
                hp = round(entity.HitPoints), -- how much life it has left
            })
        end
    end
    return enemies
end

local function build_projectiles()
    local projectiles = {}
    for _, entity in ipairs(Isaac.GetRoomEntities()) do
        -- only bullets from enemies (our own tears are in this group)
        if entity.Type == EntityType.ENTITY_PROJECTILE then
            table.insert(projectiles, {
                x = round(entity.Position.X),
                y = round(entity.Position.Y),
                vx = round1(entity.Velocity.X),
                vy = round1(entity.Velocity.Y),
            })
        end
    end
    return projectiles
end

local function build_room()
    local room = Game():GetRoom()
    local top_left = room:GetTopLeftPos()
    local bottom_right = room:GetBottomRightPos()

    return {
        x1 = round(top_left.X),
        y1 = round(top_left.Y),
        x2 = round(bottom_right.X),
        y2 = round(bottom_right.Y),
        clear = room:IsClear() -- true when all enemies are defeated
    }
end

local function build_state()
    local game = Game()
    local player = Isaac.GetPlayer(0)

    return {
        frame = game:GetFrameCount(), -- starts from 1 in a new run (not when we continue a saved run)
        player = {
            x = round(player.Position.X),
            y = round(player.Position.Y),
            -- speed -> we need it to know where the player is going
            vx = round1(player.Velocity.X),
            vy = round1(player.Velocity.Y),
            hearts = player:GetHearts(), -- half hearts: 2 = one full red heart
            max_hearts = player:GetMaxHearts(),
        },
        enemies = build_enemies(),
        projectiles = build_projectiles(),
        room = build_room(),
    }
end

-- Python presses the right stick click (R3) on the virtual pad to ask for a new run.
-- The agent never uses this button, so it cannot reset by mistake.
-- 13 is the right stick click (R3).
local RESET_BUTTON = 13
local RESET_COMMAND = "restart"

local function reset_requested()
    -- we do not know which controller number the virtual pad gets, so we check them all
    for controller = 0, 3 do
        if Input.IsButtonTriggered(RESET_BUTTON, controller) then
            return true
        end
    end
    return false
end

-- TEMPORARY: show what the game receives from each controller.
-- Remove it when the pad problem is solved.
local function debug_input()
    local player = Isaac.GetPlayer(0)
    for controller = 0, 3 do
        local move = Input.GetActionValue(ButtonAction.ACTION_RIGHT, controller)
        local shoot = Input.GetActionValue(ButtonAction.ACTION_SHOOTRIGHT, controller)
        if move > 0 or shoot > 0 then
            Isaac.DebugString("[DEBUG] controller " .. controller .. " right=" .. move
                .. " shoot_right=" .. shoot .. " | player uses " .. player.ControllerIndex)
        end
    end
end

-- write one line every 4 updates, not every update
-- the game runs 30 updates per second, so we write about 7.5 lines per second
-- the log is smaller. We will choose the final value in the env step.
local WRITE_EVERY = 4

local function on_update()
    debug_input()
    if reset_requested() then
        Isaac.ExecuteCommand(RESET_COMMAND)
        return
    end
    if Game():GetFrameCount() % WRITE_EVERY ~= 0 then
        return -- not a frame we need: do nothing
    end
    Isaac.DebugString(LOG_PREFIX .. json.encode(build_state()))
end

-- Called when a run starts or when a saved run is continued.
-- We write a line with "event", so Python knows that a new episode begins.
local function on_game_started(_, is_continued)
    local seed = Game():GetSeeds():GetStartSeedString()
    local event = { event = "game_started", continued = is_continued, seed = seed }
    Isaac.DebugString(LOG_PREFIX .. json.encode(event))
end

-- MC_POST_UPDATE runs once per game update (30 times per second).
mod:AddCallback(ModCallbacks.MC_POST_UPDATE, on_update)
mod:AddCallback(ModCallbacks.MC_POST_GAME_STARTED, on_game_started)