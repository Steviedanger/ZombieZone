"""Endless wave spawning with milestone difficulty spikes every 5 waves."""

import math
import random

import pygame

from . import settings
from .zombie import Zombie


class WaveManager:
    """Owns the live zombie list and drives the spawn schedule.

    Flow per wave:
      1. A short break (WAVE_BREAK_TIME) before the wave begins.
      2. Zombies spawn one at a time on a SPAWN_INTERVAL until the wave's
         quota is reached.
      3. When all spawned zombies are dead, the next wave starts.
    """

    def __init__(self, sound_manager=None):
        self.sound = sound_manager
        self.wave = 0
        self.zombies = []
        self.to_spawn = 0          # remaining zombies to spawn this wave
        self.spawn_timer = 0.0
        self.break_timer = settings.WAVE_BREAK_TIME
        self.in_break = True
        self.last_was_milestone = False

    # -- Wave math ------------------------------------------------------------
    def _zombie_count(self, wave):
        count = settings.WAVE_BASE_ZOMBIES + (wave - 1) * settings.WAVE_ZOMBIE_INCREMENT
        if wave % settings.WAVE_MILESTONE == 0:
            count += settings.WAVE_MILESTONE_BONUS
        return count

    def _zombie_speed(self, wave):
        speed = settings.ZOMBIE_BASE_SPEED + (wave - 1) * settings.ZOMBIE_SPEED_PER_WAVE
        return min(speed, settings.ZOMBIE_SPEED_CAP)

    def _zombie_health(self, wave):
        return settings.ZOMBIE_BASE_HEALTH + (wave - 1) * settings.ZOMBIE_HEALTH_PER_WAVE

    def is_milestone(self, wave):
        return wave > 0 and wave % settings.WAVE_MILESTONE == 0

    # -- Lifecycle ------------------------------------------------------------
    def _start_next_wave(self):
        self.wave += 1
        self.to_spawn = self._zombie_count(self.wave)
        self.spawn_timer = 0.0
        self.in_break = False
        self.last_was_milestone = self.is_milestone(self.wave)
        if self.last_was_milestone and self.sound:
            self.sound.play("wave_milestone")

    def _spawn_one(self, player_pos):
        """Spawn a single zombie just off-screen around the player."""
        angle = random.uniform(0, math.tau)
        # Distance from player: past the screen edge so they enter from outside.
        radius = (math.hypot(settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT) / 2
                  + settings.SPAWN_MARGIN)
        x = player_pos[0] + math.cos(angle) * radius
        y = player_pos[1] + math.sin(angle) * radius
        # Clamp into the world so zombies never spawn outside the playfield.
        x = max(settings.ZOMBIE_RADIUS,
                min(x, settings.WORLD_WIDTH - settings.ZOMBIE_RADIUS))
        y = max(settings.ZOMBIE_RADIUS,
                min(y, settings.WORLD_HEIGHT - settings.ZOMBIE_RADIUS))

        zombie = Zombie((x, y), self._zombie_speed(self.wave),
                        self._zombie_health(self.wave))
        self.zombies.append(zombie)
        if self.sound:
            self.sound.play("zombie_groan")

    def update(self, dt, player):
        """Advance spawning and zombie AI. Returns total damage dealt to player."""
        # Between waves: count down, then kick off the next wave.
        if self.in_break:
            self.break_timer -= dt
            if self.break_timer <= 0:
                self._start_next_wave()
            return 0

        # Spawn phase.
        if self.to_spawn > 0:
            self.spawn_timer -= dt
            if self.spawn_timer <= 0:
                self._spawn_one(player.pos)
                self.to_spawn -= 1
                self.spawn_timer = settings.SPAWN_INTERVAL

        # Update zombies and accumulate damage to the player.
        damage = 0
        groaned = False
        for z in self.zombies:
            dealt = z.update(dt, player, self.zombies)
            if dealt > 0:
                damage += dealt
                if not groaned and self.sound:
                    self.sound.play("zombie_groan")
                    groaned = True

        # Wave complete? (all spawned and all dead) -> start a break.
        if self.to_spawn == 0 and not self.zombies:
            self.in_break = True
            self.break_timer = settings.WAVE_BREAK_TIME

        return damage

    def remove_dead(self):
        """Drop dead zombies; return how many were removed (for scoring)."""
        before = len(self.zombies)
        self.zombies = [z for z in self.zombies if z.alive]
        return before - len(self.zombies)

    def reset(self):
        self.wave = 0
        self.zombies.clear()
        self.to_spawn = 0
        self.spawn_timer = 0.0
        self.break_timer = settings.WAVE_BREAK_TIME
        self.in_break = True
        self.last_was_milestone = False

    def draw(self, surface, camera):
        for z in self.zombies:
            z.draw(surface, camera)
