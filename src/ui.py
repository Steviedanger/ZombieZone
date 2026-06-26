"""HUD and all screen overlays for ZombieZone.

Handles:
  - In-game HUD  (health bar, weapon, ammo, wave, score, mute icon)
  - Wave-milestone banner
  - Pause overlay
  - Game-over screen with name entry
  - Leaderboard screen
  - Main menu
"""

import pygame
from . import settings


# ---------------------------------------------------------------------------
# Tiny helpers
# ---------------------------------------------------------------------------

def _draw_rect_alpha(surface, color, rect, alpha=180):
    """Draw a filled rect with alpha onto *surface*."""
    s = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    s.fill((*color[:3], alpha))
    surface.blit(s, (rect.x, rect.y))


def _center_text(surface, text, font, color, cy, shadow=True):
    """Render *text* horizontally centered at vertical position *cy*."""
    img = font.render(text, True, color)
    x = (surface.get_width() - img.get_width()) // 2
    if shadow:
        sh = font.render(text, True, (0, 0, 0))
        surface.blit(sh, (x + 2, cy + 2))
    surface.blit(img, (x, cy))
    return img.get_height()


# ---------------------------------------------------------------------------
# UIManager
# ---------------------------------------------------------------------------

class UIManager:
    """Owns all font objects and exposes draw_* methods."""

    def __init__(self):
        pygame.font.init()

        # Font sizes
        self.font_tiny   = pygame.font.SysFont("consolas", 16, bold=False)
        self.font_small  = pygame.font.SysFont("consolas", 20, bold=True)
        self.font_medium = pygame.font.SysFont("consolas", 30, bold=True)
        self.font_large  = pygame.font.SysFont("consolas", 52, bold=True)
        self.font_title  = pygame.font.SysFont("consolas", 78, bold=True)

        # Name-entry buffer (used on game-over screen)
        self.name_input   = ""
        self.name_max_len = 12

        # Wave banner timer (seconds remaining to show banner)
        self._banner_timer   = 0.0
        self._banner_text    = ""
        self._banner_color   = settings.YELLOW

    # -----------------------------------------------------------------------
    # HUD
    # -----------------------------------------------------------------------

    def draw_hud(self, surface, player, wave, score, muted):
        W = surface.get_width()

        # --- Health bar (top-left) ---
        bar_x, bar_y, bar_w, bar_h = 18, 18, 220, 22
        _draw_rect_alpha(surface, settings.UI_BG, pygame.Rect(bar_x - 4, bar_y - 4, bar_w + 8, bar_h + 8))
        pygame.draw.rect(surface, settings.DARK_RED, (bar_x, bar_y, bar_w, bar_h))
        hp_ratio = max(0, player.health / player.max_health)
        hp_color = settings.HEALTH_GOOD if hp_ratio > 0.4 else settings.HEALTH_BAD
        pygame.draw.rect(surface, hp_color, (bar_x, bar_y, int(bar_w * hp_ratio), bar_h))
        pygame.draw.rect(surface, settings.WHITE, (bar_x, bar_y, bar_w, bar_h), 2)

        hp_label = self.font_tiny.render(f"HP  {player.health}/{player.max_health}", True, settings.WHITE)
        surface.blit(hp_label, (bar_x + 4, bar_y + 3))

        # --- Weapon & ammo (below health) ---
        wdef = player.weapon.definition
        ammo_str = "∞" if player.weapon.ammo < 0 else str(player.weapon.ammo)
        weapon_txt = self.font_small.render(
            f"{wdef['name']}  [{ammo_str}]", True, wdef["color"]
        )
        surface.blit(weapon_txt, (bar_x, bar_y + bar_h + 8))

        # --- Wave & Score (top-right) ---
        panel_w = 200
        _draw_rect_alpha(surface, settings.UI_BG,
                         pygame.Rect(W - panel_w - 14, 10, panel_w, 66))
        wave_img  = self.font_small.render(f"WAVE  {wave}", True, settings.ORANGE)
        score_img = self.font_small.render(f"SCORE {score}", True, settings.WHITE)
        surface.blit(wave_img,  (W - wave_img.get_width()  - 18, 16))
        surface.blit(score_img, (W - score_img.get_width() - 18, 44))

        # --- Mute icon (top-center) ---
        self._draw_mute_icon(surface, muted)

    def _draw_mute_icon(self, surface, muted):
        cx = surface.get_width() // 2
        label = self.font_tiny.render(
            "[ M ] MUTED" if muted else "[ M ] SOUND ON",
            True,
            settings.GREY if muted else settings.WHITE,
        )
        surface.blit(label, (cx - label.get_width() // 2, 8))

    # -----------------------------------------------------------------------
    # Wave banner
    # -----------------------------------------------------------------------

    def show_banner(self, text, color=None, duration=2.5):
        self._banner_text  = text
        self._banner_color = color or settings.YELLOW
        self._banner_timer = duration

    def update_banner(self, dt):
        if self._banner_timer > 0:
            self._banner_timer -= dt

    def draw_banner(self, surface):
        if self._banner_timer <= 0:
            return
        alpha = min(255, int(self._banner_timer * 200))
        img = self.font_large.render(self._banner_text, True, self._banner_color)
        # shadow
        sh  = self.font_large.render(self._banner_text, True, (0, 0, 0))
        x   = (surface.get_width()  - img.get_width())  // 2
        y   = (surface.get_height() - img.get_height()) // 2 - 40
        tmp = pygame.Surface(img.get_size(), pygame.SRCALPHA)
        tmp.fill((0, 0, 0, 0))
        tmp.blit(sh,  (2, 2))
        tmp.blit(img, (0, 0))
        tmp.set_alpha(alpha)
        surface.blit(tmp, (x, y))

    # -----------------------------------------------------------------------
    # Pause overlay
    # -----------------------------------------------------------------------

    def draw_pause(self, surface):
        _draw_rect_alpha(surface, (0, 0, 0),
                         pygame.Rect(0, 0, surface.get_width(), surface.get_height()),
                         alpha=140)
        cy = surface.get_height() // 2 - 60
        cy += _center_text(surface, "PAUSED", self.font_title, settings.WHITE, cy) + 16
        _center_text(surface, "Press  P  to resume", self.font_medium, settings.GREY, cy)

    # -----------------------------------------------------------------------
    # Game-over screen
    # -----------------------------------------------------------------------

    def draw_game_over(self, surface, score, wave, high_scores):
        """Draw game-over screen.

        Returns the current name_input string so the caller can save it.
        """
        W, H = surface.get_width(), surface.get_height()
        _draw_rect_alpha(surface, (0, 0, 0), pygame.Rect(0, 0, W, H), alpha=200)

        cy = 60
        cy += _center_text(surface, "YOU DIED", self.font_title, settings.RED, cy) + 10
        cy += _center_text(surface, f"Wave {wave}   |   Score {score}",
                           self.font_medium, settings.WHITE, cy) + 24

        # Top-5 scores mini-table
        _draw_rect_alpha(surface, settings.UI_PANEL,
                         pygame.Rect(W // 2 - 180, cy, 360, min(len(high_scores), 5) * 28 + 16))
        cy += 8
        for i, entry in enumerate(high_scores[:5]):
            line = f"{i+1}.  {entry['name']:<12}  {entry['score']:>6}"
            color = settings.YELLOW if entry["score"] == score else settings.LIGHT_GREY if i % 2 == 0 else settings.GREY
            img = self.font_small.render(line, True, color)
            surface.blit(img, (W // 2 - img.get_width() // 2, cy))
            cy += 28
        cy += 20

        # Name-entry prompt
        _center_text(surface, "Enter your name and press ENTER to save:",
                     self.font_small, settings.LIGHT_GREY, cy)
        cy += 32
        box_w, box_h = 320, 42
        box_rect = pygame.Rect(W // 2 - box_w // 2, cy, box_w, box_h)
        pygame.draw.rect(surface, settings.UI_PANEL, box_rect, border_radius=6)
        pygame.draw.rect(surface, settings.ORANGE, box_rect, 2, border_radius=6)
        name_img = self.font_medium.render(self.name_input + "|", True, settings.WHITE)
        surface.blit(name_img, (box_rect.x + 10, box_rect.y + 6))
        cy += box_h + 20

        _center_text(surface, "R  — restart     Q  — quit to menu",
                     self.font_small, settings.GREY, cy)

        return self.name_input

    def handle_name_input(self, event):
        """Feed a KEYDOWN event; returns True if the player pressed ENTER."""
        if event.type != pygame.KEYDOWN:
            return False
        if event.key == pygame.K_RETURN and self.name_input.strip():
            name = self.name_input.strip()
            self.name_input = ""
            return name          # caller receives the confirmed name string
        if event.key == pygame.K_BACKSPACE:
            self.name_input = self.name_input[:-1]
        elif event.unicode.isprintable() and len(self.name_input) < self.name_max_len:
            self.name_input += event.unicode
        return False

    # -----------------------------------------------------------------------
    # Full leaderboard screen
    # -----------------------------------------------------------------------

    def draw_leaderboard(self, surface, scores):
        W, H = surface.get_width(), surface.get_height()
        surface.fill(settings.UI_BG)

        cy = 40
        cy += _center_text(surface, "LEADERBOARD", self.font_title, settings.YELLOW, cy) + 20

        if not scores:
            _center_text(surface, "No scores yet — survive a wave first!",
                         self.font_medium, settings.GREY, cy)
        else:
            col_x = W // 2 - 220
            header = self.font_small.render(
                f"{'#':<4}{'NAME':<14}{'SCORE':>8}{'WAVE':>8}", True, settings.ORANGE
            )
            surface.blit(header, (col_x, cy))
            cy += 30
            pygame.draw.line(surface, settings.GREY,
                             (col_x, cy), (col_x + 440, cy), 1)
            cy += 8

            for i, entry in enumerate(scores[:settings.MAX_SCORES]):
                color = settings.YELLOW if i == 0 else (settings.WHITE if i % 2 == 0 else settings.GREY)
                row = self.font_small.render(
                    f"{i+1:<4}{entry['name']:<14}{entry['score']:>8}{entry.get('wave', '?'):>8}",
                    True, color,
                )
                surface.blit(row, (col_x, cy))
                cy += 28

        cy = H - 60
        _center_text(surface, "Press  ESC  or  BACKSPACE  to go back",
                     self.font_small, settings.GREY, cy)

    # -----------------------------------------------------------------------
    # Main menu
    # -----------------------------------------------------------------------

    def draw_main_menu(self, surface, blink_on):
        W, H = surface.get_width(), surface.get_height()
        surface.fill(settings.UI_BG)

        # Decorative scanline grid
        for y in range(0, H, 40):
            pygame.draw.line(surface, (30, 32, 40), (0, y), (W, y), 1)
        for x in range(0, W, 40):
            pygame.draw.line(surface, (30, 32, 40), (x, 0), (x, H), 1)

        cy = H // 5
        cy += _center_text(surface, "ZOMBIE", self.font_title, settings.RED, cy) + 4
        cy += _center_text(surface, "ZONE",   self.font_title, settings.WHITE, cy) + 40

        options = [
            ("PLAY",        settings.GREEN),
            ("LEADERBOARD", settings.YELLOW),
            ("QUIT",        settings.RED),
        ]
        for label, color in options:
            cy += _center_text(surface, label, self.font_medium, color, cy) + 12

        cy += 20
        if blink_on:
            _center_text(surface, "Use mouse to click  or  press keys below",
                         self.font_small, settings.GREY, cy)

        # Key hints at the bottom
        hints = self.font_tiny.render(
            "ENTER — Play     L — Leaderboard     ESC — Quit",
            True, settings.GREY,
        )
        surface.blit(hints, (W // 2 - hints.get_width() // 2, H - 36))

    def get_menu_rects(self, surface_height):
        """Return dict of label -> pygame.Rect for menu hit-testing."""
        W = settings.SCREEN_WIDTH
        H = surface_height
        cy = H // 5
        # Approximate the layout from draw_main_menu; font_title ~78px, font_medium ~30px
        cy += 78 + 4   # "ZOMBIE"
        cy += 78 + 40  # "ZONE"
        rects = {}
        for label in ("PLAY", "LEADERBOARD", "QUIT"):
            rects[label] = pygame.Rect(W // 4, cy, W // 2, 34)
            cy += 34 + 12
        return rects


# ---------------------------------------------------------------------------
# Missing color alias (settings uses LIGHT_GREY sometimes)
# ---------------------------------------------------------------------------
# Guard so import works even if settings doesn't define it.
if not hasattr(settings, "LIGHT_GREY"):
    settings.LIGHT_GREY = (180, 180, 180)
if not hasattr(settings, "GREY"):
    settings.GREY = settings.GREY if hasattr(settings, "GREY") else (90, 90, 90)