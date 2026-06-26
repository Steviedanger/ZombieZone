"""Audio playback with graceful fallbacks and a global mute toggle.

If an asset file is missing (e.g. you haven't downloaded the OpenGameArt packs
yet), the game still runs silently for that sound instead of crashing.
"""

import os

import pygame

from . import settings


class SoundManager:
    SOUND_FILES = {
        "pistol_shot": "pistol_shot.wav",
        "shotgun_shot": "shotgun_shot.wav",
        "rifle_shot": "rifle_shot.wav",
        "zombie_groan": "zombie_groan.wav",
        "player_hit": "player_hit.wav",
        "wave_milestone": "wave_milestone.wav",
    }
    MUSIC_FILE = "background_music.mp3"

    def __init__(self, assets_dir):
        self.sounds_dir = os.path.join(assets_dir, "sounds")
        self.muted = False
        self.sounds = {}
        self.music_loaded = False
        self._audio_ok = False

        # Mixer may be unavailable on headless machines; degrade gracefully.
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            self._audio_ok = True
        except pygame.error:
            self._audio_ok = False

        if self._audio_ok:
            self._load_sounds()
            self._load_music()

    # -- Loading --------------------------------------------------------------
    def _load_sounds(self):
        for key, filename in self.SOUND_FILES.items():
            path = os.path.join(self.sounds_dir, filename)
            if os.path.exists(path):
                try:
                    snd = pygame.mixer.Sound(path)
                    snd.set_volume(settings.SFX_VOLUME)
                    self.sounds[key] = snd
                except pygame.error:
                    pass  # Corrupt/unsupported file: skip silently.

    def _load_music(self):
        path = os.path.join(self.sounds_dir, self.MUSIC_FILE)
        if os.path.exists(path):
            try:
                pygame.mixer.music.load(path)
                pygame.mixer.music.set_volume(settings.MUSIC_VOLUME)
                self.music_loaded = True
            except pygame.error:
                self.music_loaded = False

    # -- Playback -------------------------------------------------------------
    def play(self, key):
        """Play a one-shot sound effect by key, respecting the mute state."""
        if self.muted or not self._audio_ok:
            return
        snd = self.sounds.get(key)
        if snd is not None:
            snd.play()

    def play_music(self):
        if not self._audio_ok or not self.music_loaded:
            return
        if not self.muted:
            pygame.mixer.music.play(-1)  # loop forever

    def stop_music(self):
        if self._audio_ok and self.music_loaded:
            pygame.mixer.music.stop()

    # -- Mute -----------------------------------------------------------------
    def toggle_mute(self):
        """Flip mute state for all audio. Returns the new muted bool."""
        self.muted = not self.muted
        if not self._audio_ok:
            return self.muted
        if self.muted:
            pygame.mixer.music.pause()
        elif self.music_loaded:
            # Resume (or start) the loop after unmuting.
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.unpause()
            else:
                pygame.mixer.music.play(-1)
        return self.muted
