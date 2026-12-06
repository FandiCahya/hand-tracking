"""Musik latar dan efek suara gestur.

Musik dibaca dari folder ``music/`` (mp3, ogg, wav, flac) dan diputar
sebagai playlist yang berulang. Efek suara opsional dibaca dari folder
``sounds/`` dengan nama file: rain/thunder, heart/love, disco/metal.
"""

import os
import time

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

try:
    import pygame
except ImportError:  # pygame belum terpasang
    pygame = None

from .config import (
    AUDIO_EXTENSIONS,
    MUSIC_DIR,
    MUSIC_VOLUME,
    SFX_COOLDOWN,
    SFX_VOLUME,
    SOUND_DIR,
)

SFX_ALIASES = {
    "rain": ("rain", "thunder", "hujan"),
    "heart": ("heart", "love", "hati"),
    "disco": ("disco", "metal", "disko"),
}


def list_audio(folder):
    """Daftar file audio di sebuah folder (urut nama)."""
    if not os.path.isdir(folder):
        return []
    return sorted(
        os.path.join(folder, name)
        for name in os.listdir(folder)
        if name.lower().endswith(AUDIO_EXTENSIONS)
    )


def _init_mixer():
    if pygame is None:
        print("[audio] pygame belum terpasang. Jalankan: pip install pygame")
        return False
    if pygame.mixer.get_init():
        return True
    try:
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        return True
    except Exception as exc:
        print(f"[audio] Audio tidak tersedia: {exc}")
        return False


class MusicPlayer:
    """Playlist musik latar dengan kontrol putar/jeda, pindah lagu, volume."""

    def __init__(self, folder=MUSIC_DIR, volume=MUSIC_VOLUME):
        self.folder = folder
        self.volume = volume
        self.tracks = list_audio(folder)
        self.index = 0
        self.available = False
        self.paused = False
        self._error = ""

    def start(self):
        if not self.tracks:
            self._error = f"tidak ada lagu di {os.path.basename(self.folder)}/"
            print(f"[audio] {self._error.capitalize()}. "
                  "Tambahkan file .mp3/.ogg/.wav ke folder tersebut.")
            return False
        if not _init_mixer():
            self._error = "pygame tidak tersedia / mixer gagal"
            return False

        self.available = True
        pygame.mixer.music.set_volume(self.volume)
        return self._play_current()

    def _play_current(self):
        if not self.available:
            return False
        path = self.tracks[self.index]
        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(self.volume)
            pygame.mixer.music.play()
            self.paused = False
            return True
        except Exception as exc:
            print(f"[audio] Gagal memutar {os.path.basename(path)}: {exc}")
            return False

    def update(self):
        """Pindah ke lagu berikutnya saat lagu selesai."""
        if not (self.available and not self.paused):
            return
        if not pygame.mixer.music.get_busy():
            self.next()

    def next(self):
        if not (self.available and self.tracks):
            return
        self.index = (self.index + 1) % len(self.tracks)
        self._play_current()

    def prev(self):
        if not (self.available and self.tracks):
            return
        self.index = (self.index - 1) % len(self.tracks)
        self._play_current()

    def toggle(self):
        if not self.available:
            return
        if self.paused:
            pygame.mixer.music.unpause()
            self.paused = False
        else:
            pygame.mixer.music.pause()
            self.paused = True

    def change_volume(self, delta):
        self.volume = max(0.0, min(1.0, self.volume + delta))
        if self.available:
            pygame.mixer.music.set_volume(self.volume)

    def status_text(self):
        if not self.tracks:
            return "Musik: tambahkan lagu ke folder music/"
        if not self.available:
            return f"Musik: {self._error}" if self._error else "Musik: nonaktif"
        name = os.path.basename(self.tracks[self.index])
        state = "jeda" if self.paused else "putar"
        return f"Musik [{state} {self.volume * 100:.0f}%]: {name}"

    def stop(self):
        if pygame is None:
            return
        try:
            if pygame.mixer.get_init():
                pygame.mixer.music.stop()
                pygame.mixer.quit()
        except Exception:
            pass
        self.available = False


class SoundBoard:
    """Efek suara pendek yang dipicu saat gestur mulai terdeteksi."""

    def __init__(self, folder=SOUND_DIR, volume=SFX_VOLUME, cooldown=SFX_COOLDOWN):
        self.volume = volume
        self.cooldown = cooldown
        self.sounds = {}
        self.available = False
        self._last_played = {}

        paths = {}
        for key, names in SFX_ALIASES.items():
            for name in names:
                path = self._find(folder, name)
                if path:
                    paths[key] = path
                    break
        if not paths or not _init_mixer():
            return

        for key, path in paths.items():
            try:
                sound = pygame.mixer.Sound(path)
                sound.set_volume(self.volume)
                self.sounds[key] = sound
                print(f"[audio] SFX {key}: {os.path.basename(path)}")
            except Exception as exc:
                print(f"[audio] Gagal memuat {os.path.basename(path)}: {exc}")
        self.available = bool(self.sounds)

    @staticmethod
    def _find(folder, name):
        if not os.path.isdir(folder):
            return None
        for ext in AUDIO_EXTENSIONS:
            path = os.path.join(folder, name + ext)
            if os.path.isfile(path):
                return path
        return None

    def play(self, key):
        sound = self.sounds.get(key)
        if sound is None:
            return
        now = time.monotonic()
        if now - self._last_played.get(key, -999.0) < self.cooldown:
            return
        self._last_played[key] = now
        try:
            sound.play()
        except Exception:
            pass

    def stop(self):
        if pygame is not None and pygame.mixer.get_init():
            try:
                pygame.mixer.stop()
            except Exception:
                pass
