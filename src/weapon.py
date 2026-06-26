"""Weapons, bullets, and weapon pickups."""

import math

import pygame

from . import settings


class Bullet:
    """A single projectile travelling through world space."""

    def __init__(self, pos, direction, weapon_def):
        self.pos = pygame.math.Vector2(pos)
        self.start = pygame.math.Vector2(pos)
        self.velocity = direction * weapon_def["bullet_speed"]
        self.damage = weapon_def["damage"]
        self.max_range = weapon_def["range"]
        self.color = weapon_def["color"]
        self.radius = settings.BULLET_RADIUS
        self.alive = True

    def update(self, dt):
        self.pos += self.velocity * dt
        # Bullets die once they exceed the weapon's range.
        if self.pos.distance_to(self.start) >= self.max_range:
            self.alive = False

    def rect(self):
        return pygame.Rect(int(self.pos.x - self.radius),
                           int(self.pos.y - self.radius),
                           self.radius * 2, self.radius * 2)

    def draw(self, surface, camera):
        sx, sy = camera.apply(self.pos)
        pygame.draw.circle(surface, self.color, (int(sx), int(sy)), self.radius)


class Weapon:
    """Fires bullets according to its definition; enforces a fire cooldown."""

    def __init__(self, key):
        self.key = key
        self.definition = settings.WEAPONS[key]
        self.cooldown_timer = 0.0

    @property
    def name(self):
        return self.definition["name"]

    @property
    def sound_key(self):
        return self.definition["sound"]

    def update(self, dt):
        if self.cooldown_timer > 0:
            self.cooldown_timer -= dt

    def can_fire(self):
        return self.cooldown_timer <= 0

    def fire(self, origin, aim_angle):
        """Return a list of Bullets, or [] if still on cooldown.

        ``aim_angle`` is in radians. Shotguns emit several pellets across a
        spread; single-shot weapons get a tiny random-free deterministic jitter
        via the spread value applied symmetrically.
        """
        if not self.can_fire():
            return []
        self.cooldown_timer = self.definition["fire_cooldown"]

        pellets = self.definition["pellets"]
        spread = math.radians(self.definition["spread"])
        bullets = []
        for i in range(pellets):
            if pellets == 1:
                angle = aim_angle
            else:
                # Spread pellets evenly across [-spread/2, +spread/2].
                t = i / (pellets - 1)  # 0..1
                angle = aim_angle - spread / 2 + t * spread
            direction = pygame.math.Vector2(math.cos(angle), math.sin(angle))
            bullets.append(Bullet(origin, direction, self.definition))
        return bullets


class WeaponPickup:
    """A weapon lying on the ground that the player can walk over to collect."""

    def __init__(self, pos, weapon_key):
        self.pos = pygame.math.Vector2(pos)
        self.weapon_key = weapon_key
        self.definition = settings.WEAPONS[weapon_key]
        self.size = settings.PICKUP_SIZE
        self.collected = False
        self._bob = 0.0  # purely cosmetic vertical bob

    def rect(self):
        half = self.size / 2
        return pygame.Rect(int(self.pos.x - half), int(self.pos.y - half),
                           self.size, self.size)

    def update(self, dt):
        self._bob = (self._bob + dt * 3) % (math.tau)

    def draw(self, surface, camera, font):
        sx, sy = camera.apply(self.pos)
        bob = math.sin(self._bob) * 4
        half = self.size / 2
        box = pygame.Rect(int(sx - half), int(sy - half + bob),
                          self.size, self.size)
        # Glow/backing so pickups are easy to spot on the dark ground.
        pygame.draw.rect(surface, settings.UI_PANEL, box.inflate(8, 8),
                         border_radius=6)
        pygame.draw.rect(surface, self.definition["color"], box,
                         border_radius=5)
        pygame.draw.rect(surface, settings.WHITE, box, width=2,
                         border_radius=5)
        # First letter of the weapon name as a simple icon.
        letter = self.definition["name"][0]
        label = font.render(letter, True, settings.BLACK)
        surface.blit(label, label.get_rect(center=box.center))
