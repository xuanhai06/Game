"""Các thành phần giao diện dùng chung (khung, nút, chữ)."""
import math

import pygame

from dacvu.config import *
from dacvu.assets import *
from dacvu.weapon_fx import *
from dacvu.sound import *
from dacvu.maps.tiled_entities import *
from dacvu.input_keys import *
from dacvu.entities import *


class UIWidgetsMixin:
    """Các thành phần giao diện dùng chung (khung, nút, chữ)."""

    def outlined_surface(self, string, size, color, outline=(40, 22, 8), thick=2):
        """Chữ có viền, dựng một lần rồi nhớ lại (khỏi vẽ lại 24 lần mỗi khung hình)."""
        cache = self.__dict__.setdefault("outline_cache", {})
        key = (string, size, color, outline, thick)
        if key not in cache:
            font = self.fonts[size]
            base, edge = font.render(string, True, color), font.render(string, True, outline)
            surf = pygame.Surface((base.get_width() + 2 * thick, base.get_height() + 2 * thick),
                                  pygame.SRCALPHA)
            for dx in range(2 * thick + 1):
                for dy in range(2 * thick + 1):
                    if dx != thick or dy != thick:
                        surf.blit(edge, (dx, dy))
            surf.blit(base, (thick, thick))
            cache[key] = surf
        return cache[key]

    def otext(self, string, size, pos, color=UI_CREAM, anchor="center", outline=UI_OUTLINE, thick=2):
        """Chữ có viền nâu (đã nhớ sẵn), cùng kiểu với tiêu đề màn chọn màn."""
        surf = self.outlined_surface(string, size, color, outline, thick)
        self.screen.blit(surf, surf.get_rect(**{anchor: pos}))

    def draw_frame(self, rect, selected=False, alpha=238, plate=10, thick=3, glow=None):
        """Khung vàng góc kim loại trên nền xanh đêm: dùng chung cho nút, bảng, hộp thoại.
        selected: nền vàng sẫm + viền sáng. glow: truyền số giây để quầng sáng vàng nhấp nhô."""
        s = self.screen
        if selected and glow is not None:
            pulse = 0.65 + 0.35 * math.sin(glow * 5)
            pad = 14
            halo = pygame.Surface((rect.w + 2 * pad, rect.h + 2 * pad), pygame.SRCALPHA)
            base = pygame.Rect(pad, pad, rect.w, rect.h)
            for k in range(1, 9):
                pygame.draw.rect(halo, (255, 190, 70, int(120 * pulse * (1 - k / 9) ** 2)),
                                 base.inflate(k * 2, k * 2), 2)
            s.blit(halo, (rect.x - pad, rect.y - pad))
        face = pygame.Surface(rect.size, pygame.SRCALPHA)
        face.fill((UI_NAVY_SEL if selected else UI_NAVY) + (alpha,))
        s.blit(face, rect.topleft)
        pygame.draw.rect(s, UI_GOLD_DARK, rect, thick)
        pygame.draw.rect(s, UI_GOLD_LIGHT if selected else UI_GOLD,
                         rect.inflate(-thick, -thick), max(1, thick // 2))
        for cx, cy in ((rect.left, rect.top), (rect.right, rect.top),
                       (rect.left, rect.bottom), (rect.right, rect.bottom)):
            tile = pygame.Rect(cx - plate // 2, cy - plate // 2, plate, plate)      # góc kim loại
            pygame.draw.rect(s, (86, 92, 108), tile)
            pygame.draw.rect(s, UI_GOLD, tile, 2 if plate >= 12 else 1)
            if plate >= 12:
                pygame.draw.circle(s, (20, 24, 34), (cx, cy), 2)

    def draw_plate_button(self, rect, label, selected, size=20, seconds=None):
        """Nút khung vàng. Chữ tự nhỏ lại nếu dài quá khung."""
        self.draw_frame(rect, selected, 240, 10, 3, seconds)
        for sz in [x for x in (28, 20, 16, 14) if x <= size] or [14]:
            if self.fonts[sz].size(label)[0] <= rect.w - 28:
                break
        self.otext(label, sz, rect.center, UI_GOLD_LIGHT if selected else UI_CREAM)

    def draw_gold_bar(self, rect, ratio):
        """Thanh trượt (âm lượng): lòng tối, ruột vàng có vệt sáng, vạch chia mười phần."""
        s = self.screen
        ratio = max(0.0, min(1.0, ratio))
        pygame.draw.rect(s, (14, 16, 26), rect)
        fill = int((rect.w - 4) * ratio)
        if fill > 0:
            pygame.draw.rect(s, UI_GOLD, (rect.x + 2, rect.y + 2, fill, rect.h - 4))
            pygame.draw.rect(s, (255, 232, 160), (rect.x + 2, rect.y + 2, fill, max(2, rect.h // 4)))
        for k in range(1, 10):
            x = rect.x + 2 + int((rect.w - 4) * k / 10)
            pygame.draw.line(s, (60, 46, 22), (x, rect.bottom - 5), (x, rect.bottom - 3), 1)
        pygame.draw.rect(s, UI_GOLD, rect, 2)

    def draw_game_title(self, cy, sub=None):
        """Tên game chữ vàng có viền, hoa văn hai bên (dùng cho menu chính và chọn màn)."""
        s = self.screen
        w = s.get_width()
        title = self.outlined_surface(MENU_TITLE, 44, UI_TITLE)
        trect = title.get_rect(center=(w // 2, cy))
        s.blit(title, trect)
        for sign in (-1, 1):                                      # hoa văn hai bên tiêu đề
            xe = w // 2 + sign * (trect.w // 2 + 22)
            pygame.draw.line(s, UI_GOLD, (xe + sign * 16, trect.centery),
                             (xe + sign * 110, trect.centery), 2)
            pygame.draw.polygon(s, UI_GOLD, [(xe, trect.centery - 9), (xe + 9, trect.centery),
                                             (xe, trect.centery + 9), (xe - 9, trect.centery)], 2)
        if sub:
            self.otext(sub, 20, (w // 2, trect.bottom + 22), UI_CREAM, thick=1)

    def draw_menu_button(self, rect, label, action, selected, seconds, size=28):
        """Một nút của menu / bảng tạm dừng; riêng "volume" có thanh trượt vàng."""
        if action != "volume":
            self.draw_plate_button(rect, label, selected, size, seconds)
            return
        self.draw_frame(rect, selected, 240, 10, 3, seconds)
        self.otext(label, 20, (rect.x + 20, rect.centery), UI_GOLD_LIGHT if selected else UI_CREAM,
                   "midleft")
        bar = pygame.Rect(rect.x + int(rect.w * 0.42), rect.centery - 7,
                          rect.w - int(rect.w * 0.42) - 70, 14)
        self.draw_gold_bar(bar, self.volume / 10)
        self.otext(f"{self.volume}/10", 16, (rect.right - 14, rect.centery), UI_CREAM, "midright", thick=1)

    def draw_scroll(self, cx, cy, label, width=250, height=42):
        """Băng giấy cuộn có hai đuôi xẻ, như nhãn "CHỌN MÀN CHƠI" trong ảnh mẫu."""
        s = self.screen
        top = cy - height // 2
        for sign in (-1, 1):
            xi, xo = cx + sign * (width // 2 - 8), cx + sign * (width // 2 + 40)
            pts = [(xi, top + 8), (xo, top + 8), (xo - sign * 16, cy + 8),
                   (xo, top + height + 8), (xi, top + height + 8)]
            pygame.draw.polygon(s, (186, 158, 108), pts)
            pygame.draw.polygon(s, (104, 74, 36), pts, 2)
        body = pygame.Rect(cx - width // 2, top, width, height)
        pygame.draw.rect(s, (230, 210, 166), body)
        pygame.draw.rect(s, (104, 74, 36), body, 2)
        pygame.draw.line(s, (196, 170, 120), (body.x + 6, body.y + 5), (body.right - 7, body.y + 5), 1)
        self.text(label, 20, body.center, (62, 40, 16), "center", shadow=False)

    # ------------------------------------------------ vẽ
    def text(self, string, size, pos, color=(255, 255, 255), anchor="topleft",
             shadow=True):
        font = self.fonts[size]
        if shadow:
            shade = font.render(string, True, (0, 0, 0))
            self.screen.blit(shade, shade.get_rect(**{anchor: (pos[0] + 1, pos[1] + 1)}))
        image = font.render(string, True, color)
        self.screen.blit(image, image.get_rect(**{anchor: pos}))

    def wrap(self, string, size, width):
        lines, line = [], ""
        for word in string.split():
            test = (line + " " + word).strip()
            if self.fonts[size].size(test)[0] > width and line:
                lines.append(line)
                line = word
            else:
                line = test
        return lines + [line]

    def panel(self, rect, alpha=215):
        shade = pygame.Surface(rect.size, pygame.SRCALPHA)
        shade.fill((10, 14, 24, alpha))
        self.screen.blit(shade, rect.topleft)
        pygame.draw.rect(self.screen, (170, 190, 220), rect, 2)

    def bar(self, rect, ratio, color):
        pygame.draw.rect(self.screen, (25, 25, 30), rect)
        pygame.draw.rect(self.screen, color,
                         (rect.x, rect.y, int(rect.w * max(0, min(1, ratio))), rect.h))
        pygame.draw.rect(self.screen, UI_GOLD, rect, 2)

    def hud_bar(self, rect, ratio, color, border=UI_GOLD):
        """Thanh HUD bo tròn: nền tối, phần đầy có vệt sáng phía trên, viền khung."""
        r = rect.h // 2
        pygame.draw.rect(self.screen, (16, 18, 28), rect, border_radius=r)
        fill = int(rect.w * max(0.0, min(1.0, ratio)))
        if fill > 0:
            bar = pygame.Rect(rect.x, rect.y, fill, rect.h)
            pygame.draw.rect(self.screen, color, bar, border_radius=r)
            light = tuple(min(255, c + 70) for c in color)
            shine = pygame.Rect(rect.x + 3, rect.y + 2, max(0, fill - 6), max(2, rect.h // 4))
            if shine.w > 0:
                pygame.draw.rect(self.screen, light, shine, border_radius=shine.h // 2)
        pygame.draw.rect(self.screen, border, rect, 2, border_radius=r)

        # (đã ẩn hai dòng chữ "Cử chỉ: ..." và "G: tắt camera")

    def banner(self, title, sub, color):
        w, h = self.screen.get_size()
        shade = pygame.Surface((w, h), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 150))
        self.screen.blit(shade, (0, 0))
        self.draw_frame(pygame.Rect(w // 2 - 240, h // 2 - 118, 480, 176), False, 240, 16, 4)
        edge = (70, 12, 12) if (color[0] > 200 and color[1] < 130) else UI_OUTLINE
        self.otext(title, 44, (w // 2, h // 2 - 54), color, outline=edge)
        cy = h // 2 - 12
        for sign in (-1, 1):                                  # hoa văn vàng dưới tiêu đề
            xe = w // 2 + sign * 14
            pygame.draw.line(self.screen, UI_GOLD, (xe + sign * 8, cy), (xe + sign * 130, cy), 2)
        pygame.draw.polygon(self.screen, UI_GOLD, [(w // 2, cy - 7), (w // 2 + 7, cy),
                                                   (w // 2, cy + 7), (w // 2 - 7, cy)], 2)
        self.otext(sub, 20, (w // 2, h // 2 + 24), UI_CREAM, thick=1)
