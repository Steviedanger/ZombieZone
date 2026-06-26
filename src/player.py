"""The player character: WASD/arrow key movement, mouse aiming, shooting.

Xbox controller support (if connected):
  Left  stick        — move
  Right stick        — aim
  Right trigger (RT) — shoot
  Start button       — pause (handled in main.py via JOYBUTTONDOWN)
"""

import math

import pygame

from . import settings
from .weapon import Weapon

# ---------------------------------------------------------------------------
# Controller constants
# ---------------------------------------------------------------------------
AXIS_LEFT_X   = 0   # left  stick horizontal
AXIS_LEFT_Y   = 1   # left  stick vertical
AXIS_RIGHT_X  = 2   # right stick horizontal
AXIS_RIGHT_Y  = 3   # right stick vertical
AXIS_RT       = 5   # right trigger (Xbox layout; -1.0 = released, 1.0 = full)

STICK_DEADZONE    = 0.15   # ignore tiny stick drift
TRIGGER_THRESHOLD = 0.1    # how far RT must be pressed to fire

BUTTON_START = 7           # Xbox "Start" / "Menu" button index


class Player:
    def __init__(self, pos):
        self.pos           = pygame.math.Vector2(pos)
        self.radius        = settings.PLAYER_RADIUS
        self.speed         = settings.PLAYER_SPEED
        self.max_health    = settings.PLAYER_MAX_HEALTH
        self.health        = self.max_health
        self.weapon        = Weapon(settings.DEFAULT_WEAPON)
        self.aim_angle     = 0.0
        self.invuln_timer  = 0.0

        # Controller state
        self._joystick        = None
        self._trigger_firing  = False   # True when RT is held
        self._init_joystick()

    # -----------------------------------------------------------------------
    # Controller setup
    # -----------------------------------------------------------------------

    def _init_joystick(self):
        """Grab the first available joystick, if any."""
        pygame.joystick.init()
        if pygame.joystick.get_count() > 0:
            self._joystick = pygame.joystick.Joystick(0)
            self._joystick.init()

    def refresh_joystick(self):
        """Call this after a JOYDEVICEADDED/REMOVED event to re-detect."""
        self._joystick = None
        self._init_joystick()

    @property
    def has_controller(self):
        return self._joystick is not None

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    @property
    def alive(self):
        return self.health > 0

    def rect(self):
        return pygame.Rect(
            int(self.pos.x - self.radius),
            int(self.pos.y - self.radius),
            self.radius * 2,
            self.radius * 2,
        )

    # -----------------------------------------------------------------------
    # Update
    # -----------------------------------------------------------------------

    def handle_movement(self, dt, keys):
        """Keyboard/arrow-key movement. Controller movement applied separately."""
        move = pygame.math.Vector2(0, 0)
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            move.y -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            move.y += 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            move.x -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            move.x += 1

        # Blend in left-stick input so keyboard + controller both work.
        if self._joystick:
            lx = self._joystick.get_axis(AXIS_LEFT_X)
            ly = self._joystick.get_axis(AXIS_LEFT_Y)
            if abs(lx) > STICK_DEADZONE:
                move.x += lx
            if abs(ly) > STICK_DEADZONE:
                move.y += ly

        if move.length_squared() > 0:
            move = move.normalize() * self.speed * dt
            self.pos += move

        self.pos.x = max(self.radius,
                         min(self.pos.x, settings.WORLD_WIDTH  - self.radius))
        self.pos.y = max(self.radius,
                         min(self.pos.y, settings.WORLD_HEIGHT - self.radius))

    def aim_at(self, world_mouse):
        """Aim toward a world-space mouse position (keyboard/mouse mode)."""
        delta = world_mouse - self.pos
        if delta.length_squared() > 0:
            self.aim_angle = math.atan2(delta.y, delta.x)

        # Right stick overrides mouse aim when the stick is pushed.
        if self._joystick:
            rx = self._joystick.get_axis(AXIS_RIGHT_X)
            ry = self._joystick.get_axis(AXIS_RIGHT_Y)
            if abs(rx) > STICK_DEADZONE or abs(ry) > STICK_DEADZONE:
                self.aim_angle = math.atan2(ry, rx)

    def wants_to_shoot(self):
        """True when the right trigger is held (controller shoot intent)."""
        if not self._joystick:
            return False
        rt = self._joystick.get_axis(AXIS_RT)
        # RT axis goes from -1.0 (released) to +1.0 (fully pressed).
        return rt > (TRIGGER_THRESHOLD * 2 - 1)

    def update(self, dt):
        self.weapon.update(dt)
        if self.invuln_timer > 0:
            self.invuln_timer -= dt

    # -----------------------------------------------------------------------
    # Actions
    # -----------------------------------------------------------------------

    def shoot(self):
        """Fire bullets. Returns (bullets, fired_bool)."""
        if not self.weapon.can_fire():
            return [], False
        muzzle = self.pos + pygame.math.Vector2(
            math.cos(self.aim_angle), math.sin(self.aim_angle)
        ) * (self.radius + 6)
        bullets = self.weapon.fire(muzzle, self.aim_angle)
        return bullets, len(bullets) > 0

    def pick_up(self, weapon_key):
        self.weapon = Weapon(weapon_key)

    def take_damage(self, amount):
        """Apply damage if not invulnerable. Returns True if hit."""
        if self.invuln_timer > 0:
            return False
        self.health        = max(0, self.health - amount)
        self.invuln_timer  = settings.PLAYER_HIT_INVULN
        return True

    # -----------------------------------------------------------------------
    # Draw
    # -----------------------------------------------------------------------

    def draw(self, surface, camera):
        sx, sy  = camera.apply(self.pos)
        center  = (int(sx), int(sy))

        body_color = settings.PLAYER_COLOR
        if self.invuln_timer > 0 and int(self.invuln_timer * 20) % 2 == 0:
            body_color = settings.RED

        pygame.draw.circle(surface, body_color, center, self.radius)
        pygame.draw.circle(surface, settings.DARK_GREY, center, self.radius,
                           width=2)

        barrel_len = self.radius + 14
        end = (sx + math.cos(self.aim_angle) * barrel_len,
               sy + math.sin(self.aim_angle) * barrel_len)
        pygame.draw.line(surface, settings.DARK_GREY, center, end, 6)
        pygame.draw.line(surface, self.weapon.definition["color"], center,
                         end, 3)