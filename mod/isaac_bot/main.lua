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

-- Two decimals: enough for the stick position
local function round2(value)
    return math.floor(value * 100 + 0.5) / 100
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

-- What the player is pressing now, as two sticks from -1 to 1 (y up = positive).
-- GetActionValue works with any device: keyboard, real pad or virtual pad.
local function build_input()
    local controller = Isaac.GetPlayer(0).ControllerIndex

    local function axis(negative, positive)
        local value = Input.GetActionValue(positive, controller)
            - Input.GetActionValue(negative, controller)
        return round2(value)
    end

    return {
        mx = axis(ButtonAction.ACTION_LEFT, ButtonAction.ACTION_RIGHT),
        my = axis(ButtonAction.ACTION_DOWN, ButtonAction.ACTION_UP),
        sx = axis(ButtonAction.ACTION_SHOOTLEFT, ButtonAction.ACTION_SHOOTRIGHT),
        sy = axis(ButtonAction.ACTION_SHOOTDOWN, ButtonAction.ACTION_SHOOTUP),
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
        input = build_input(),
    }
end

-- Python presses the right stick click (R3) on the virtual pad to ask for a new run.
-- The agent never uses this button, so it cannot reset by mistake.
-- 13 is the right stick click (R3).
local RESET_BUTTON = 13

-- Every new run starts from the same seed, so all episodes begin in the same map.
-- The seed must be a valid one: we took it from a game_started event.
local RESET_SEED = "NLPW KLHX"
local RESET_COMMAND = "seed " .. RESET_SEED

-- IsButtonTriggered is true only for one frame, and our update can miss it.
-- So we read IsButtonPressed (true while the button is down)
-- and find the moment it goes down ourselves.
local reset_was_down = false

local function reset_requested()
    -- read the button only from the controller that moves the player
    local controller = Isaac.GetPlayer(0).ControllerIndex
    local down = Input.IsButtonPressed(RESET_BUTTON, controller)
    local requested = down and not reset_was_down
    reset_was_down = down
    return requested
end

-- write one line every 4 updates, not every update
-- the game runs 30 updates per second, so we write about 7.5 lines per second
-- the log is smaller. We will choose the final value in the env step.
local WRITE_EVERY = 4

local function on_update()
    if reset_requested() then
        Isaac.ExecuteCommand(RESET_COMMAND)
        return -- the run is restarting: no state to write now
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