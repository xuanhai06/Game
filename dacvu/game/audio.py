"""Nhạc nền và âm lượng."""
from pathlib import Path

import pygame

from dacvu.config import *
from dacvu.assets import *
from dacvu.weapon_fx import *
from dacvu.sound import *
from dacvu.maps.tiled_entities import *
from dacvu.input_keys import *
from dacvu.entities import *


class AudioMixin:
    """Nhạc nền và âm lượng."""

    # ------------------------------------------------ nhạc + âm lượng
    def start_music(self):
        """Phát lặp assets/music.ogg|mp3|wav hoặc Nhac_nen.wav trong "Am Thanh"; nạp luôn hiệu ứng."""
        self.sfx.load()
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            files = self.sfx.find_files()
            candidates = [files.get(MUSIC_FILE.lower())]
            candidates += [ASSETS / name for name in ("music.ogg", "music.mp3", "music.wav")]
            for path in candidates:
                if path is not None and Path(path).exists():
                    pygame.mixer.music.load(str(path))
                    pygame.mixer.music.play(-1)
                    break
            else:
                print("[âm thanh] không thấy nhạc nền (Nhac_nen.wav)")
            self.apply_volume()
        except Exception as err:
            print(f"[âm thanh] không phát được nhạc nền: {err}")

    def apply_volume(self):
        try:
            pygame.mixer.music.set_volume(MUSIC_GAIN * self.volume / 10)
        except Exception:
            pass
        self.sfx.set_master(self.volume / 10)

    def music_pause(self, paused):
        """Tắt tạm nhạc nền khi thắng/thua để nghe rõ tiếng; mở lại khi vào màn mới."""
        try:
            if paused:
                pygame.mixer.music.pause()
            else:
                pygame.mixer.music.unpause()
        except Exception:
            pass

    def set_volume(self, value):
        self.volume = max(0, min(10, value))
        self.apply_volume()
        self.save()
