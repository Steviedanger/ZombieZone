"""Zombie enemies with simple chase-and-attack AI."""

import math

import pygame

from . import settings


class Zombie:
    def __init__(self, pos, speed, health):
        self.pos = pygame.math.Vector2(pos)
        self.radius = settings.ZOMBIE_RADIUS
        self.speed = speed
        self.max_health = health
        self.health = health
        self.damage = settings.ZOMBIE_DAMAGE
        self.attack_timer = 0.0  # cooldown until it can bite again
        self.alive = True
        self._wobble = (pos[0] + pos[1]) % math.tau  # desync animation phase

    @property
    def is_dead(self):
        return self.health <= 0

    def rect(self):
        return pygame.Rect(int(self.pos.x - self.radius),
                           int(self.pos.y - self.radius),
                           self.radius * 2, self.radius * 2)

    def update(self, dt, player, others):
        """Chase the player and bite on contact. Returns damage dealt this frame."""
        if self.attack_timer > 0:
            self.attack_timer -= dt
        self._wobble = (self._wobble + dt * 6) % math.tau

        to_player = player.pos - self.pos
        dist = to_player.length()
        contact = self.radius + player.radius

        if dist > contact:
            if dist > 0:
                direction = to_player / dist
                self.pos += direction * self.speed * dt
            self._separate(others)
            return 0

        # In contact: bite if the cooldown has elapsed.
        if self.attack_timer <= 0:
            self.attack_timer = settings.ZOMBIE_ATTACK_COOLDOWN
            return self.damage
        return 0

    def _separate(self, others):
        """Light push-apart so the horde doesn't stack into one dot."""
        for other in others:
            if other is self:
                continue
            delta = self.pos - other.pos
            d = delta.length()
            min_dist = self.radius + other.radius
            if 0 < d < min_dist:
                self.pos += (delta / d) * (min_dist - d) * 0.5

    def take_damage(self, amount):
        self.health -= amount
        if self.health <= 0:
            self.alive = False

    def draw(self, surface, camera):
        sx, sy = camera.apply(self.pos)
        wobble = math.sin(self._wobble) * 2
        center = (int(sx + wobble), int(sy))

        pygame.draw.circle(surface, settings.ZOMBIE_GREEN, center, self.radius)
        pygame.draw.circle(surface, settings.ZOMBIE_DARK, center, self.radius,
                           width=2)
        # Two little eyes facing roughly toward movement for character.
        eye_off = self.radius * 0.4
        pygame.draw.circle(surface, settings.DARK_RED,
                           (center[0] - int(eye_off), center[1] - 3), 3)
        pygame.draw.circle(surface, settings.DARK_RED,
                           (center[0] + int(eye_off), center[1] - 3), 3)

        # Health bar above the zombie when wounded.
        if self.health < self.max_health:
            bar_w = self.radius * 2
            bar_h = 4
            x = center[0] - self.radius
            y = center[1] - self.radius - 9
            pct = max(0, self.health / self.max_health)
            pygame.draw.rect(surface, settings.DARK_RED, (x, y, bar_w, bar_h))
            pygame.draw.rect(surface, settings.HEALTH_GOOD,
                             (x, y, int(bar_w * pct), bar_h))
