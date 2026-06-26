"""ZombieZone — entry point and game-state machine.

States
------
  MENU        — main menu
  PLAYING     — active gameplay
  PAUSED      — gameplay frozen, overlay shown
  GAME_OVER   — death screen + name entry
  LEADERBOARD — full leaderboard view

Run with:  python main.py
"""

import sys
import os
import random

import pygame

from src import settings
from src.camera        import Camera
from src.player        import Player, BUTTON_START
from src.zombie        import Zombie
from src.weapon        import Weapon, WeaponPickup
from src.wave_manager  import WaveManager
from src.leaderboard   import Leaderboard
from src.sound_manager import SoundManager
from src.ui            import UIManager


# ---------------------------------------------------------------------------
# States
# ---------------------------------------------------------------------------
MENU        = "menu"
PLAYING     = "playing"
PAUSED      = "paused"
GAME_OVER   = "game_over"
LEADERBOARD = "leaderboard"

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")


# ---------------------------------------------------------------------------
# World helpers
# ---------------------------------------------------------------------------

def draw_world(surface, camera):
    surface.fill(settings.GROUND)
    ts      = settings.TILE_SIZE
    start_x = (camera.offset.x // ts) * ts
    start_y = (camera.offset.y // ts) * ts
    end_x   = camera.offset.x + settings.SCREEN_WIDTH  + ts
    end_y   = camera.offset.y + settings.SCREEN_HEIGHT + ts

    x = start_x
    while x < end_x:
        pygame.draw.line(surface, settings.GROUND_LINE,
                         (int(x - camera.offset.x), 0),
                         (int(x - camera.offset.x), settings.SCREEN_HEIGHT), 1)
        x += ts

    y = start_y
    while y < end_y:
        pygame.draw.line(surface, settings.GROUND_LINE,
                         (0, int(y - camera.offset.y)),
                         (settings.SCREEN_WIDTH, int(y - camera.offset.y)), 1)
        y += ts


def spawn_pickups():
    pickups = []
    margin  = 200
    for weapon_key, count in settings.PICKUP_COUNTS.items():
        for _ in range(count):
            x = random.randint(margin, settings.WORLD_WIDTH  - margin)
            y = random.randint(margin, settings.WORLD_HEIGHT - margin)
            pickups.append(WeaponPickup((x, y), weapon_key))
    return pickups


# ---------------------------------------------------------------------------
# Game
# ---------------------------------------------------------------------------

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode(
            (settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)
        )
        pygame.display.set_caption(settings.TITLE)
        self.clock  = pygame.time.Clock()

        self.ui     = UIManager()
        self.sounds = SoundManager(ASSETS_DIR)
        self.lb     = Leaderboard()

        self.state    = MENU
        self.muted    = False
        self._blink   = True
        self._blink_t = 0.0

        self.player   = None
        self.camera   = None
        self.bullets  = []
        self.pickups  = []
        self.wave_mgr = None
        self.score    = 0

    # -----------------------------------------------------------------------
    # Lifecycle
    # -----------------------------------------------------------------------

    def _start_game(self):
        cx = settings.WORLD_WIDTH  // 2
        cy = settings.WORLD_HEIGHT // 2
        self.player   = Player((cx, cy))
        self.camera   = Camera()
        self.camera.update(self.player.pos)
        self.bullets  = []
        self.pickups  = spawn_pickups()
        self.wave_mgr = WaveManager()
        self.score    = 0
        self.state    = PLAYING
        self.sounds.play_music()

    def _end_game(self):
        self.state = GAME_OVER
        self.sounds.stop_music()
        self.sounds.play("player_hit")

    # -----------------------------------------------------------------------
    # Main loop
    # -----------------------------------------------------------------------

    def run(self):
        while True:
            dt = self.clock.tick(settings.FPS) / 1000.0
            dt = min(dt, 0.05)

            self._handle_events()

            if   self.state == MENU:        self._update_menu(dt)
            elif self.state == PLAYING:     self._update_playing(dt)
            elif self.state == GAME_OVER:   self._update_game_over(dt)

            self._draw()
            pygame.display.flip()

    # -----------------------------------------------------------------------
    # Events
    # -----------------------------------------------------------------------

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            # Controller connected/disconnected
            if event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                if self.player:
                    self.player.refresh_joystick()

            # Mute toggle
            if event.type == pygame.KEYDOWN and event.key == pygame.K_m:
                self.muted = self.sounds.toggle_mute()

            # Controller Start button — pause from anywhere in PLAYING
            if (event.type == pygame.JOYBUTTONDOWN
                    and event.button == BUTTON_START
                    and self.state == PLAYING):
                self.state = PAUSED

            if   self.state == MENU:        self._event_menu(event)
            elif self.state == PLAYING:     self._event_playing(event)
            elif self.state == PAUSED:      self._event_paused(event)
            elif self.state == GAME_OVER:   self._event_game_over(event)
            elif self.state == LEADERBOARD: self._event_leaderboard(event)

    # -----------------------------------------------------------------------
    # MENU
    # -----------------------------------------------------------------------

    def _update_menu(self, dt):
        self._blink_t += dt
        if self._blink_t >= 0.6:
            self._blink   = not self._blink
            self._blink_t = 0.0

    def _event_menu(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self._start_game()
            elif event.key == pygame.K_l:
                self.state = LEADERBOARD
            elif event.key == pygame.K_ESCAPE:
                pygame.quit(); sys.exit()

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            rects = self.ui.get_menu_rects(settings.SCREEN_HEIGHT)
            mx, my = pygame.mouse.get_pos()
            if rects["PLAY"].collidepoint(mx, my):
                self._start_game()
            elif rects["LEADERBOARD"].collidepoint(mx, my):
                self.state = LEADERBOARD
            elif rects["QUIT"].collidepoint(mx, my):
                pygame.quit(); sys.exit()

    # -----------------------------------------------------------------------
    # PLAYING
    # -----------------------------------------------------------------------

    def _update_playing(self, dt):
        keys        = pygame.key.get_pressed()
        mouse_pos   = pygame.mouse.get_pos()
        mouse_world = self.camera.screen_to_world(mouse_pos)

        # Player
        self.player.handle_movement(dt, keys)
        self.player.aim_at(pygame.math.Vector2(mouse_world))
        self.player.update(dt)

        # Shoot — mouse left-click OR controller right trigger
        shooting = pygame.mouse.get_pressed()[0] or self.player.wants_to_shoot()
        if shooting:
            new_bullets, fired = self.player.shoot()
            if fired:
                self.bullets.extend(new_bullets)
                self.sounds.play(self.player.weapon.definition["sound"])

        # Camera
        self.camera.update(self.player.pos)

        # Bullets
        for b in self.bullets:
            b.update(dt)
        self.bullets = [b for b in self.bullets if b.alive]

        # Wave manager
        prev_wave = self.wave_mgr.wave
        damage    = self.wave_mgr.update(dt, self.player)

        # Wave start banner
        if self.wave_mgr.wave != prev_wave:
            wave = self.wave_mgr.wave
            if wave % settings.WAVE_MILESTONE == 0:
                self.ui.show_banner(f"WAVE {wave} — MILESTONE!", settings.ORANGE, 3.0)
                self.sounds.play("wave_milestone")
            else:
                self.ui.show_banner(f"WAVE {wave}", settings.YELLOW, 2.0)

        # Apply wave damage to player
        if damage > 0:
            hit = self.player.take_damage(damage)
            if hit:
                self.sounds.play("player_hit")

        # Bullet <-> Zombie collisions
        dead_bullets = set()
        for bi, b in enumerate(self.bullets):
            for z in self.wave_mgr.zombies:
                if not z.alive:
                    continue
                if (b.pos - z.pos).length() < z.radius + b.radius:
                    z.take_damage(b.damage)
                    dead_bullets.add(bi)
                    if not z.alive:
                        self.score += settings.ZOMBIE_SCORE
                        self.sounds.play("zombie_groan")
                    break
        self.bullets = [b for i, b in enumerate(self.bullets)
                        if i not in dead_bullets]

        self.wave_mgr.remove_dead()

        # Pickup collection
        remaining = []
        for p in self.pickups:
            p.update(dt)
            dist = (p.pos - self.player.pos).length()
            if dist < self.player.radius + settings.PICKUP_SIZE // 2:
                self.player.pick_up(p.weapon_key)
                self.sounds.play("pistol_shot")
            else:
                remaining.append(p)
        self.pickups = remaining

        self.ui.update_banner(dt)

        if not self.player.alive:
            self._end_game()

    def _event_playing(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_p, pygame.K_ESCAPE):
                self.state = PAUSED

    # -----------------------------------------------------------------------
    # PAUSED
    # -----------------------------------------------------------------------

    def _event_paused(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_p, pygame.K_ESCAPE):
                self.state = PLAYING
        # Start button also unpauses
        if (event.type == pygame.JOYBUTTONDOWN
                and event.button == BUTTON_START):
            self.state = PLAYING

    # -----------------------------------------------------------------------
    # GAME OVER
    # -----------------------------------------------------------------------

    def _update_game_over(self, dt):
        pass

    def _event_game_over(self, event):
        result = self.ui.handle_name_input(event)
        if result:
            self.lb.add_score(result, self.score, self.wave_mgr.wave)

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                self._start_game()
            elif event.key == pygame.K_q:
                self.state = MENU

    # -----------------------------------------------------------------------
    # LEADERBOARD
    # -----------------------------------------------------------------------

    def _event_leaderboard(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                self.state = MENU

    # -----------------------------------------------------------------------
    # Draw
    # -----------------------------------------------------------------------

    def _draw(self):
        if self.state == MENU:
            self.ui.draw_main_menu(self.screen, self._blink)

        elif self.state in (PLAYING, PAUSED):
            draw_world(self.screen, self.camera)

            for p in self.pickups:
                p.draw(self.screen, self.camera, self.ui.font_medium)
            for b in self.bullets:
                b.draw(self.screen, self.camera)

            self.wave_mgr.draw(self.screen, self.camera)
            self.player.draw(self.screen, self.camera)

            self.ui.draw_hud(self.screen, self.player,
                             self.wave_mgr.wave, self.score, self.muted)
            self.ui.draw_banner(self.screen)

            if self.state == PAUSED:
                self.ui.draw_pause(self.screen)

        elif self.state == GAME_OVER:
            draw_world(self.screen, self.camera)
            self.wave_mgr.draw(self.screen, self.camera)
            self.player.draw(self.screen, self.camera)
            self.ui.draw_game_over(
                self.screen, self.score,
                self.wave_mgr.wave,
                self.lb.scores,
            )

        elif self.state == LEADERBOARD:
            self.ui.draw_leaderboard(self.screen, self.lb.scores)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    Game().run()
PYEOF