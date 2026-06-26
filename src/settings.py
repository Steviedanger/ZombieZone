"""Central configuration for ZombieZone.

All tunable constants live here so the rest of the codebase reads cleanly and
balance tweaks happen in one place.
"""

# --- Display -----------------------------------------------------------------
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
TITLE = "ZombieZone"

# --- World -------------------------------------------------------------------
# The world is much larger than the screen; the camera scrolls across it.
WORLD_WIDTH = 4000
WORLD_HEIGHT = 4000
TILE_SIZE = 100  # size of the background grid cell (for the scrolling effect)

# --- Colors (R, G, B) --------------------------------------------------------
BLACK = (0, 0, 0)
WHITE = (240, 240, 240)
GREY = (90, 90, 90)
DARK_GREY = (30, 30, 30)
GROUND = (38, 42, 36)
GROUND_LINE = (48, 54, 46)
RED = (210, 60, 60)
DARK_RED = (120, 30, 30)
GREEN = (90, 180, 70)
ZOMBIE_GREEN = (104, 140, 70)
ZOMBIE_DARK = (70, 96, 48)
YELLOW = (240, 220, 90)
ORANGE = (240, 150, 60)
BLUE = (80, 140, 220)
PLAYER_COLOR = (220, 210, 190)
HEALTH_GOOD = (80, 200, 90)
HEALTH_BAD = (200, 70, 70)
UI_BG = (18, 18, 22)
UI_PANEL = (28, 30, 38)

# --- Player ------------------------------------------------------------------
PLAYER_RADIUS = 18
PLAYER_SPEED = 280          # pixels per second
PLAYER_MAX_HEALTH = 100
PLAYER_HIT_INVULN = 0.5     # seconds of invulnerability after taking a hit

# --- Zombies -----------------------------------------------------------------
ZOMBIE_RADIUS = 16
ZOMBIE_BASE_HEALTH = 40
ZOMBIE_BASE_SPEED = 70      # pixels per second (wave 1)
ZOMBIE_SPEED_PER_WAVE = 6   # added speed per wave
ZOMBIE_SPEED_CAP = 240
ZOMBIE_DAMAGE = 10
ZOMBIE_ATTACK_COOLDOWN = 0.8  # seconds between bites
ZOMBIE_HEALTH_PER_WAVE = 4
ZOMBIE_SCORE = 10           # points per kill

# --- Weapons -----------------------------------------------------------------
# Each weapon: damage, fire_cooldown (s), bullet_speed, pellets, spread (deg),
# bullet_range (px), color, and a display name.
WEAPONS = {
    "pistol": {
        "name": "Pistol",
        "damage": 25,
        "fire_cooldown": 0.32,
        "bullet_speed": 720,
        "pellets": 1,
        "spread": 2,
        "range": 700,
        "color": YELLOW,
        "sound": "pistol_shot",
    },
    "shotgun": {
        "name": "Shotgun",
        "damage": 18,
        "fire_cooldown": 0.75,
        "bullet_speed": 640,
        "pellets": 7,
        "spread": 22,
        "range": 420,
        "color": ORANGE,
        "sound": "shotgun_shot",
    },
    "rifle": {
        "name": "Rifle",
        "damage": 30,
        "fire_cooldown": 0.12,
        "bullet_speed": 900,
        "pellets": 1,
        "spread": 4,
        "range": 900,
        "color": BLUE,
        "sound": "rifle_shot",
    },
}
DEFAULT_WEAPON = "pistol"
BULLET_RADIUS = 4

# --- Pickups -----------------------------------------------------------------
PICKUP_SIZE = 28
# How many of each weapon pickup to scatter on the map at the start.
PICKUP_COUNTS = {"shotgun": 4, "rifle": 4}

# --- Waves -------------------------------------------------------------------
WAVE_BASE_ZOMBIES = 6
WAVE_ZOMBIE_INCREMENT = 3   # extra zombies per wave
WAVE_MILESTONE = 5          # every Nth wave is a milestone (extra difficulty)
WAVE_MILESTONE_BONUS = 4    # extra zombies added on milestone waves
WAVE_BREAK_TIME = 3.0       # seconds of calm between waves
SPAWN_INTERVAL = 0.6        # seconds between individual zombie spawns
SPAWN_MARGIN = 120          # spawn this far outside the visible screen

# --- Leaderboard -------------------------------------------------------------
SCORES_FILE = "scores.json"
MAX_SCORES = 10

# --- Audio -------------------------------------------------------------------
MUSIC_VOLUME = 0.4
SFX_VOLUME = 0.6
