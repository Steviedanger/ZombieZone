# 🧟 ZombieZone

A top-down zombie survival game built with Python and Pygame.  
Survive endless waves, grab weapon pickups, and post your score to the leaderboard.

---

## Gameplay

| Control | Action |
|---|---|
| `W A S D` | Move |
| Mouse | Aim |
| Left click (hold) | Shoot |
| `P` / `ESC` | Pause |
| `M` | Mute / unmute |
| `R` (game over) | Restart |
| `Q` (game over) | Quit to menu |

- Zombies spawn in waves — every **5th wave** is a milestone with more and faster zombies  
- Pick up **Shotgun** and **Rifle** crates scattered around the map  
- Enter your name on the game-over screen to save your score  

---

## Requirements

- Python 3.9+
- Pygame 2.x

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Running the game

```bash
python main.py
```

---

## Adding sound assets (optional but recommended)

The game runs fine without sound files — it will just skip missing audio silently.  
To add sounds, download free assets from [OpenGameArt.org](https://opengameart.org) and place them in `assets/sounds/`:

| File | Suggested search on OpenGameArt |
|---|---|
| `assets/sounds/music.ogg` | "dark ambient loop" or "zombie survival music" |
| `assets/sounds/pistol_shot.wav` | "pistol shot sfx" |
| `assets/sounds/shotgun_shot.wav` | "shotgun blast sfx" |
| `assets/sounds/rifle_shot.wav` | "rifle shot sfx" |
| `assets/sounds/zombie_death.wav` | "zombie death grunt" |
| `assets/sounds/player_hit.wav` | "player hurt sfx" |
| `assets/sounds/player_death.wav` | "death sound sfx" |
| `assets/sounds/wave_milestone.wav` | "alert alarm sfx" |
| `assets/sounds/pickup.wav` | "item pickup sfx" |

> `.wav` and `.ogg` formats both work. Keep file names exactly as listed above.

---

## Project structure

```
ZombieZone/
├── main.py               # game loop & state machine
├── requirements.txt
├── scores.json           # leaderboard (auto-created)
├── assets/
│   └── sounds/           # drop audio files here
└── src/
    ├── settings.py       # all tunable constants
    ├── camera.py         # scrolling camera
    ├── player.py         # player movement, aiming, shooting
    ├── zombie.py         # zombie AI & spawning
    ├── weapon.py         # weapon stats, bullets, pickups
    ├── wave_manager.py   # wave progression logic
    ├── leaderboard.py    # score persistence
    ├── sound_manager.py  # audio wrapper
    └── ui.py             # HUD, menus, overlays
```

---

## Planned (v2)

- LAN multiplayer co-op
- More weapon types (flamethrower, grenade)
- Zombie variants (runner, tank, exploder)
- Map obstacles and barricades

---

Made with ❤️ and Pygame.