"""Hiệu ứng: chữ bay, rung màn hình, tia lửa, tiêu đề."""
import math
import random

import pygame

from dacvu.maps import loader as tm
from dacvu.config import *
from dacvu.assets import *
from dacvu.weapon_fx import *
from dacvu.sound import *
from dacvu.maps.tiled_entities import *
from dacvu.input_keys import *
from dacvu.entities import *


class EffectsMixin:
    """Hiệu ứng: chữ bay, rung màn hình, tia lửa, tiêu đề."""

    # ------------------------------------------------ hiệu ứng, vàng
    def popup(self, x, y, string, color=(255, 255, 255), size=16):
        """Chữ nổi bay lên (số sát thương, vàng...). x, y là tọa độ trong map."""
        size = min(self.fonts, key=lambda s: abs(s - size))  # chỉ có vài cỡ chữ
        self.floaters.append([x, y, string, color, 0.0, size])

    def add_shake(self, amount):
        self.shake = max(self.shake, amount)

    def sparks(self, x, y, color):
        for _ in range(7):
            self.particles.append([x, y, random.uniform(-90, 90),
                                   random.uniform(-130, -20), 0.35, color])

    def draw_floaters(self, dt):
        cam_x, cam_y = self.cam
        for f in list(self.floaters):
            f[4] += dt
            if f[4] > 0.9:
                self.floaters.remove(f)
                continue
            x = (f[0] - cam_x) * tm.SCALE
            y = (f[1] - cam_y) * tm.SCALE - f[4] * 55          # bay lên dần
            font = self.fonts[f[5]]
            shade = font.render(f[2], True, (0, 0, 0))
            image = font.render(f[2], True, f[3])
            alpha = int(255 * min(1.0, (0.9 - f[4]) / 0.35))   # mờ dần ở cuối
            for img, off in ((shade, 1), (image, 0)):
                img.set_alpha(alpha)
                self.screen.blit(img, img.get_rect(midbottom=(x + off, y + off)))

    def draw_warning(self):
        """Viền đỏ nhấp nháy quanh màn hình trong lúc cảnh báo boss sắp xuất hiện."""
        if self.warn_t is None or self.mode != "play":
            return
        w, h = self.screen.get_size()
        if getattr(self, "warn_size", None) != (w, h):
            thick = max(24, int(min(w, h) * 0.14))
            surf = pygame.Surface((w, h), pygame.SRCALPHA)
            for i in range(thick):
                a = int(230 * (1 - i / thick) ** 2)
                pygame.draw.rect(surf, (230, 20, 20, a), (i, i, w - 2 * i, h - 2 * i), 1)
            self.warn_img, self.warn_size = surf, (w, h)
        pulse = 0.45 + 0.55 * abs(math.sin((BOSS_WARNING - self.warn_t) * 5.0))
        self.warn_img.set_alpha(int(255 * pulse))
        self.screen.blit(self.warn_img, (0, 0))

    def draw_title(self, dt):
        """Chữ lớn giữa màn hình: tên màn lúc bắt đầu, cảnh báo khi boss xuất hiện."""
        if not self.title or self.mode != "play":
            return
        main, sub, color, t = self.title
        self.title[3] = t = t - dt
        if t <= 0:
            self.title = None
            return
        w, h = self.screen.get_size()
        elapsed = 2.6 - t
        alpha = int(255 * max(0.0, min(1.0, t / 0.5, elapsed / 0.25 + 0.05)))
        slide = int(max(0.0, 0.3 - elapsed) * 120)             # lướt vào từ trên
        edge = (60, 10, 10) if (color[0] > 200 and color[1] < 130) else UI_OUTLINE   # cảnh báo đỏ: viền đỏ sẫm
        ymain = int(h * 0.26) - slide
        for text, size, col, y, outline in ((main, 44, color, ymain, edge),
                                            (sub, 20, UI_CREAM, ymain + 40, UI_OUTLINE)):
            if not text:
                continue
            img = self.outlined_surface(text, size, col, outline, 2 if size > 20 else 1).copy()
            img.set_alpha(alpha)
            self.screen.blit(img, img.get_rect(center=(w // 2, y)))
            if size == 44:                                        # hoa văn vàng hai bên chữ chính
                span = img.get_width() // 2 + 20
                orn = pygame.Surface((2 * (span + 110), 22), pygame.SRCALPHA)
                mid = orn.get_width() // 2
                for sign in (-1, 1):
                    xe = mid + sign * span
                    pygame.draw.line(orn, UI_GOLD, (xe + sign * 14, 11), (xe + sign * 108, 11), 2)
                    pygame.draw.polygon(orn, UI_GOLD, [(xe, 2), (xe + 9, 11), (xe, 20), (xe - 9, 11)], 2)
                orn.set_alpha(alpha)
                self.screen.blit(orn, orn.get_rect(center=(w // 2, y)))
