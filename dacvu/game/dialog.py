"""Hộp thoại với NPC."""
import math
import random

import pygame

from dacvu.config import *
from dacvu.assets import *
from dacvu.weapon_fx import *
from dacvu.sound import *
from dacvu.maps.tiled_entities import *
from dacvu.input_keys import *
from dacvu.entities import *


class DialogMixin:
    """Hộp thoại với NPC."""

    # ------------------------------------------------ hộp thoại NPC
    def npc_portrait(self):
        """Chân dung = phần trên của NPC phóng to nguyên điểm ảnh. Trả về danh sách khung (hoặc [])."""
        cache = self.__dict__.setdefault("portrait_cache", {})
        if self.level not in cache:
            frames = anim_frames(f"npc{self.level + 1}", "idle") or [self.npc_sprite]
            out = []
            try:
                box = frames[0].get_bounding_rect()
                top_h = max(8, int(box.h * NPC_PORTRAIT_CROP))
                k = max(1, min(100 // max(1, box.w), 100 // top_h))
                for f in frames:
                    part = f.subsurface(pygame.Rect(box.x, box.y, box.w, top_h)
                                        .clip(f.get_rect())).copy()
                    out.append(pygame.transform.scale(part, (part.get_width() * k,
                                                             part.get_height() * k)))
            except Exception:
                out = []
            cache[self.level] = out
        return cache[self.level]

    def draw_dialog(self):
        s = self.screen
        w, h = s.get_size()
        seconds = pygame.time.get_ticks() / 1000
        lines = NPC_LINES[min(self.level, len(NPC_LINES) - 1)]
        index = min(self.dialog[0], len(lines) - 1)
        text = lines[index]
        box = pygame.Rect(36, h - 206, w - 72, 168)
        self.draw_frame(box, False, 242, 16, 4)
        # chân dung bên trái
        por = pygame.Rect(box.x + 22, box.y + 36, 112, 112)
        back = self.__dict__.get("portrait_bg")
        if back is None:
            back = self.portrait_bg = pygame.Surface(por.size)
            for y in range(por.h):
                k = y / por.h
                pygame.draw.line(back, (int(44 - 20 * k), int(58 - 24 * k), int(84 - 30 * k)),
                                 (0, y), (por.w, y))
        s.blit(back, por.topleft)
        frames = self.npc_portrait()
        if frames:
            img = frames[int(seconds * FPS_ANIM) % len(frames)]
            s.blit(img, img.get_rect(midbottom=(por.centerx, por.bottom - 4)))
        pygame.draw.rect(s, UI_GOLD_DARK, por.inflate(8, 8), 4)
        pygame.draw.rect(s, UI_GOLD, por.inflate(4, 4), 2)
        # tên NPC trên băng giấy cuộn gác lên mép trên khung
        name = NPC_NAMES[min(self.level, len(NPC_NAMES) - 1)]
        tx = por.right + 34
        nw = self.fonts[20].size(name)[0] + 44
        self.draw_scroll(tx + nw // 2 - 14, box.y, name, nw, 38)
        # lời thoại hiện dần từng chữ
        rows = self.wrap(text, 20, box.right - tx - 28)
        total = sum(len(r) + 1 for r in rows) - 1
        t = self.dialog[1] + self.dt
        self.dialog = (self.dialog[0], t)
        shown = min(total, int(t * NPC_TYPE_SPEED))
        self.dlg_done = shown >= total
        last_i, last_n = self.dlg_shown
        if last_i != index:
            last_n = 0
        if shown > last_n and "".join(text.split())[:1] and text[last_n:shown].strip():
            ticks = [k for k in ("tick0", "tick1", "tick2") if k in self.sfx.sounds]
            if ticks:
                self.sfx.play(random.choice(ticks), min_gap=0.055)
        self.dlg_shown = (index, shown)
        left = shown
        for n, row in enumerate(rows):
            if left <= 0:
                break
            self.text(row[:left], 20, (tx, box.y + 46 + n * 26), UI_CREAM)
            left -= len(row) + 1
        # dấu "tiếp" nhấp nháy khi đã hiện hết câu; chưa hết thì nhắc bấm để hiện nhanh
        hint = "Enter: " + ("tiếp" if self.dlg_done else "hiện hết") + "   Esc: bỏ qua"
        self.text(hint, 14, (box.right - 28, box.bottom - 24), UI_CREAM_DIM, "bottomright")
        if self.dlg_done:
            bob = int(3 * math.sin(seconds * 6))
            cx, cy = box.right - 28 - self.fonts[14].size(hint)[0] - 20, box.bottom - 32 + bob
            tri = [(cx - 8, cy - 5), (cx + 8, cy - 5), (cx, cy + 6)]
            pygame.draw.polygon(s, UI_GOLD_LIGHT, tri)
            pygame.draw.polygon(s, UI_GOLD_DARK, tri, 2)

    def near_npc(self):
        if not self.npc:
            return False
        c = self.player.rect.center
        return abs(c[0] - self.npc.centerx) < 56 and abs(c[1] - self.npc.centery) < 60
