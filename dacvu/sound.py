"""SoundBank: nạp và phát hiệu ứng âm thanh."""
import array
import math

import pygame

from dacvu.config import *


class SoundBank:
    """Nạp và phát hiệu ứng âm thanh. Máy không có loa / thiếu file thì mọi lệnh play() thành không làm gì."""

    def __init__(self):
        self.sounds, self.gain, self.last = {}, {}, {}
        self.master = 0.7
        self.ok = False

    @staticmethod
    def find_files():
        """Gom mọi file .wav/.ogg/.mp3 trong các thư mục có thể; tên so sánh không phân biệt hoa thường."""
        found = {}
        for folder in SOUND_DIRS:
            try:
                if not folder.is_dir():
                    continue
                for path in folder.iterdir():
                    if path.suffix.lower() in (".wav", ".ogg", ".mp3"):
                        found.setdefault(path.name.lower(), path)
            except OSError:
                pass
        return found

    def load(self):
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            pygame.mixer.set_num_channels(24)
        except Exception:
            return                                   # không có thiết bị âm thanh
        self.ok = True
        files = self.find_files()
        for key, (name, gain) in SFX_FILES.items():
            path = files.get(name.lower())
            if path is None:
                print(f"[âm thanh] thiếu file: {name}")
                continue
            try:
                self.sounds[key] = pygame.mixer.Sound(str(path))
                self.gain[key] = gain
            except Exception as err:
                print(f"[âm thanh] không nạp được {name}: {err}")
        self.make_ticks(files)
        self.apply()

    def make_ticks(self, files):
        """Tiếng "tích" của hộp thoại. Có file Am_thanh_tick.wav thì dùng, không thì tự tạo 3 tiếng ngắn."""
        path = files.get("am_thanh_tick.wav")
        if path is not None:
            try:
                self.sounds["tick0"], self.gain["tick0"] = pygame.mixer.Sound(str(path)), 0.5
                return
            except Exception as err:
                print(f"[âm thanh] không nạp được {path.name}: {err}")
        init = pygame.mixer.get_init()
        if not init or init[1] != -16:
            return
        rate, _, channels = init
        for n, freq in enumerate((1180, 1320, 1500)):
            count = int(rate * 0.022)
            data = array.array("h")
            for i in range(count):
                v = int(32767 * 0.5 * math.sin(2 * math.pi * freq * i / rate)
                        * math.exp(-i / (count * 0.28)))
                data.extend([v] * channels)
            try:
                self.sounds[f"tick{n}"] = pygame.mixer.Sound(buffer=data.tobytes())
                self.gain[f"tick{n}"] = 0.32
            except Exception:
                pass

    def apply(self):
        for key, snd in self.sounds.items():
            snd.set_volume(max(0.0, min(1.0, self.gain[key] * self.master)))

    def set_master(self, value):
        self.master = value
        if self.ok:
            self.apply()

    def play(self, key, min_gap=0.06):
        """Phát 1 lần. min_gap: giây tối thiểu giữa hai lần phát cùng một tiếng (tránh chồng tiếng ù)."""
        snd = self.sounds.get(key)
        if snd is None or self.master <= 0:
            return
        now = pygame.time.get_ticks() / 1000
        if now - self.last.get(key, -9.0) < min_gap:
            return
        self.last[key] = now
        try:
            snd.play()
        except Exception:
            pass

    def stop(self):
        if self.ok:
            try:
                pygame.mixer.stop()                  # cắt mọi hiệu ứng đang kêu (không đụng nhạc nền)
            except Exception:
                pass
