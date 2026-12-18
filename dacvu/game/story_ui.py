"""Màn cốt truyện khi bấm Bắt đầu."""
import pygame

from dacvu.config import *
from dacvu.assets import *
from dacvu.weapon_fx import *
from dacvu.sound import *
from dacvu.maps.tiled_entities import *
from dacvu.input_keys import *
from dacvu.entities import *


class StoryUIMixin:
    """Màn cốt truyện khi bấm Bắt đầu."""

    def story_panel(self):
        w, h = self.screen.get_size()
        return pygame.Rect(int(w * 0.04), int(h * 0.04), w - 2 * int(w * 0.04), h - 2 * int(h * 0.04))

    def draw_story(self, seconds):
        """Bảng cốt truyện: tiêu đề, 2 cột đoạn truyện có vạch đỏ, câu chốt, nút Quay Lại / Vào Trận."""
        s = self.screen
        panel = self.story_panel()
        self.draw_frame(panel, False, 240, 14, 4)
        red = (205, 58, 40)
        self.otext(STORY_TITLE, 44, (panel.centerx, panel.y + 44), UI_TITLE)
        if STORY_SUB:
            self.otext(STORY_SUB, 20, (panel.centerx, panel.y + 90), red, thick=1)
        pygame.draw.line(s, red, (panel.x + 40, panel.y + 112), (panel.right - 40, panel.y + 112), 3)

        top = panel.y + 130
        bottom = panel.bottom - 46 - 20 - 44          # chừa chỗ cho câu chốt + nút
        half = (len(STORY_PARTS) + 1) // 2
        columns = (STORY_PARTS[:half], STORY_PARTS[half:])
        col_w = (panel.w - 80 - 30) // 2
        slot = max(40, (bottom - top) // half)
        for size in (16, 14):                           # thử chữ to trước, chật thì dùng chữ nhỏ
            line_h = size + 5
            need = max(20 + 8 + line_h * len(self.wrap(body, size, col_w - 22))
                       for _, body in STORY_PARTS)
            if need <= slot - 6 or size == 14:
                break
        for c, parts in enumerate(columns):
            x = panel.x + 40 + c * (col_w + 30)
            for n, (head, body) in enumerate(parts):
                y = top + n * slot
                lines = self.wrap(body, size, col_w - 22)
                pygame.draw.rect(s, red, (x, y + 2, 5, 22 + line_h * len(lines)))
                self.otext(head, 20, (x + 16, y), UI_GOLD_LIGHT, "topleft", thick=1)
                for i, line in enumerate(lines):
                    self.text(line, size, (x + 16, y + 28 + i * line_h), UI_CREAM)
        self.otext(STORY_END, 20, (panel.centerx, panel.bottom - 20 - 46 - 26), (255, 110, 70), thick=1)
        for i, ((label, action), rect) in enumerate(zip(self.menu_items(), self.menu_rects())):
            self.draw_menu_button(rect, label, action, i == self.menu_sel, seconds, 20)
