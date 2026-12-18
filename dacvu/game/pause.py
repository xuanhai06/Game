"""Bảng tạm dừng."""
import pygame

import gesture
from dacvu.config import *
from dacvu.assets import *
from dacvu.weapon_fx import *
from dacvu.sound import *
from dacvu.maps.tiled_entities import *
from dacvu.input_keys import *
from dacvu.entities import *


class PauseMixin:
    """Bảng tạm dừng."""

    # ------------------------------------------------ bảng tạm dừng (nút bánh răng / Esc)
    def open_pause(self):
        self.mode, self.pause_sel = "pause", 0

    PAUSE_ROWS = [[0, 1], [2], [3], [4]]      # bố cục: hàng 1 có 2 nút cạnh nhau, còn lại 1 nút/hàng

    def pause_items(self):
        cam = "Bật" if (self.gesture and self.gesture.enabled) else "Tắt"
        return [("Chơi tiếp", "resume"), ("Reset", "reset"),
                ("Về menu chính", "menu"), ("Âm lượng", "volume"),
                (f"Điều khiển bằng camera: {cam}", "camera")]

    def pause_rects(self):
        w, h = self.screen.get_size()
        rh = max(34, min(50, (h - 190) // len(self.PAUSE_ROWS)))
        bw = min(440, w - 60)
        gap = 12
        top = max(90, (h - (len(self.PAUSE_ROWS) * (rh + gap) + 70)) // 2 + 60)
        rects = [None] * 5
        for r, row in enumerate(self.PAUSE_ROWS):
            y = top + r * (rh + gap)
            cw = (bw - gap * (len(row) - 1)) // len(row)
            for c, idx in enumerate(row):
                rects[idx] = pygame.Rect((w - bw) // 2 + c * (cw + gap), y, cw, rh)
        return rects

    def pause_activate(self, action):
        self.sfx.play("click", min_gap=0.1)
        if action == "resume":
            self.mode = "play"
        elif action == "reset":                  # chỉ chơi lại màn này, giữ vàng và vật phẩm
            self.go(lambda: self.open_level(self.level))
        elif action == "camera":
            if self.gesture:
                self.gesture.enabled = not self.gesture.enabled
        elif action == "menu":
            self.to_menu("main")

    def pause_key(self, k):
        items = self.pause_items()
        action = items[self.pause_sel][1]
        row = next(r for r, rw in enumerate(self.PAUSE_ROWS) if self.pause_sel in rw)
        if k == pygame.K_ESCAPE:
            self.mode = "play"
        elif k in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
            step = -1 if k in (pygame.K_UP, pygame.K_w) else 1
            nxt = self.PAUSE_ROWS[(row + step) % len(self.PAUSE_ROWS)]
            self.pause_sel = nxt[0]
        elif k in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
            right = k in (pygame.K_RIGHT, pygame.K_d)
            if action == "volume":
                self.set_volume(self.volume + (1 if right else -1))
            elif len(self.PAUSE_ROWS[row]) > 1:
                self.pause_sel = self.PAUSE_ROWS[row][1 if right else 0]
        elif k in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            self.pause_activate(action)
        return None

    def pause_mouse(self, event):
        items, rects = self.pause_items(), self.pause_rects()
        for i, rect in enumerate(rects):
            if not rect.collidepoint(event.pos):
                continue
            action = items[i][1]
            if event.type == pygame.MOUSEMOTION:
                self.pause_sel = i
                if action == "volume" and event.buttons[0]:
                    self.volume_from_mouse(rect, event.pos[0])
            elif event.button == 1:
                self.pause_sel = i
                if action == "volume":
                    self.volume_from_mouse(rect, event.pos[0])
                else:
                    self.pause_activate(action)
            return

    def draw_pause(self):
        w, h = self.screen.get_size()
        veil = pygame.Surface((w, h), pygame.SRCALPHA)
        veil.fill((0, 0, 0, 150))
        self.screen.blit(veil, (0, 0))
        items, rects = self.pause_items(), self.pause_rects()
        seconds = pygame.time.get_ticks() / 1000
        self.otext("TẠM DỪNG", 44, (w // 2, rects[0].y - 58), UI_TITLE)
        for i, ((label, action), rect) in enumerate(zip(items, rects)):
            self.draw_menu_button(rect, label, action, i == self.pause_sel, seconds,
                                  28 if action in ("resume", "reset", "menu") else 20)
        self.text("↑ ↓ ← → chọn   Enter xác nhận   Esc chơi tiếp   |   chuột: bấm trực tiếp", 14,
                  (w // 2, h - 18), (210, 215, 230), "center")
