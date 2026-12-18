"""Thanh máu, vàng, vật phẩm, nút trên màn hình."""
import math

import pygame

import gesture
from dacvu.maps import loader as tm
from dacvu.config import *
from dacvu.assets import *
from dacvu.weapon_fx import *
from dacvu.sound import *
from dacvu.maps.tiled_entities import *
from dacvu.input_keys import *
from dacvu.entities import *


class HudMixin:
    """Thanh máu, vàng, vật phẩm, nút trên màn hình."""

    def draw_hud(self):
        p, w = self.player, self.screen.get_width()
        spec = shot_spec(p.char)
        cost = spec.get("mana", 10)
        # khung nền chung cho 3 thanh
        self.draw_frame(pygame.Rect(6, 6, 290, 84), False, 185, 8, 3)
        low = p.hp / self.max_hp() < 0.3
        pulse = low and int(pygame.time.get_ticks() / 250) % 2 == 0
        self.text("HP", 14, (16, 10), (255, 150, 150))
        hp_rect = pygame.Rect(46, 11, 236, 17)
        self.hud_bar(hp_rect, p.hp / self.max_hp(), (215, 55, 55),
                     (255, 110, 110) if pulse else (205, 215, 235))
        self.text(f"{int(p.hp)}/{self.max_hp()}", 14, (hp_rect.right - 8, hp_rect.centery),
                  (255, 255, 255), "midright")
        self.text("MP", 14, (16, 32), (150, 190, 255))
        flash = p.mana_warn > 0 and int(pygame.time.get_ticks() / 120) % 2 == 0
        mp_rect = pygame.Rect(46, 33, 236, 14)
        self.hud_bar(mp_rect, p.mana / p.mana_max, (235, 70, 70) if flash else (70, 140, 255))
        self.text(f"{int(p.mana)}/{int(p.mana_max)}", 14, (mp_rect.right - 8, mp_rect.centery),
                  (255, 255, 255), "midright")
        self.text("DEF", 14, (12, 50), (235, 195, 100))        # giáp: ngay dưới thanh MP
        def_rect = pygame.Rect(46, 51, 236, 14)
        self.hud_bar(def_rect, p.armor_hp / p.armor_max, (225, 180, 70))   # tụt dần khi bị quái đánh
        self.text(f"{int(p.armor_hp + 0.999)}", 14, (def_rect.right - 8, def_rect.centery),
                  (255, 255, 255), "midright")
        ready = p.shot_cd <= 0 and p.mana >= cost      # thanh chưởng: đầy dần khi hồi, sáng khi sẵn sàng
        self.text("L", 14, (20, 67), (150, 235, 255) if ready else (140, 150, 170))
        sk_rect = pygame.Rect(46, 70, 236, 10)
        self.hud_bar(sk_rect, 1 - p.shot_cd / (spec['cd'] * self.cd_mult()), spec['color'],
                     UI_GOLD_LIGHT if ready else (110, 92, 58))
        gx = w - 14 - 38 * 2 - 8 - 110           # nhường góc phải cho 2 nút Cửa hàng / Cài đặt
        self.draw_frame(pygame.Rect(gx - 20, 6, 104, 30), False, 185, 6, 2)      # ô vàng
        pygame.draw.circle(self.screen, UI_GOLD_DARK, (gx, 21), 10)
        pygame.draw.circle(self.screen, (250, 205, 40), (gx, 21), 8)
        pygame.draw.circle(self.screen, (255, 240, 170), (gx - 2, 19), 3)
        self.otext(f"{self.gold}", 20, (gx + 16, 21), UI_GOLD_LIGHT, "midleft")
        self.draw_frame(pygame.Rect(6, 88, 290, 50), False, 170, 6, 2)          # dải vật phẩm
        x = 14
        for i, (key, _, _, _, color) in enumerate(ITEMS):
            icon = item_icon(key, color, 26)
            self.screen.blit(icon, (x, 92))
            self.text(str(i + 1), 14, (x, 118), (190, 200, 220))
            self.text(f"x{self.bag[key]}", 14, (x + 14, 118), (255, 255, 255))
            x += 48
        if p.speed_t > 0 or p.power_t > 0 or p.shield:
            tags = (["Tốc độ %ds" % p.speed_t] if p.speed_t > 0 else []) \
                + (["Sức mạnh %ds" % p.power_t] if p.power_t > 0 else []) \
                + (["Có giáp"] if p.shield else [])
            self.text("  ".join(tags), 14, (14, 144), (150, 230, 255))
        if self.combo >= 2:
            hot = min(1.0, self.combo / 12)
            color = (255, int(235 - 120 * hot), int(120 - 80 * hot))
            self.otext(f"{self.combo} COMBO", 28, (14, 164), color, "topleft")
            self.bar(pygame.Rect(14, 200, 120, 5), self.combo_t / 2.2, (255, 190, 90))
        objective = OBJECTIVES[min(self.level, len(OBJECTIVES) - 1)]
        done = self.boss and self.boss.dead
        small = w < 1100         # cửa sổ nhỏ: dời nhiệm vụ xuống góc phải cho khỏi đè thanh máu
        info = self.wave_hud() if self.spawn_mode else None
        if info:                 # đang trong các đợt: tên đợt, nhiệm vụ, tiến độ (3 dòng)
            col_head = (140, 255, 160) if self.wave_state == "break" else (255, 255, 255)
            rows = [(info[0], col_head), (info[1], (255, 235, 140)), (info[2], (255, 200, 120))]
        else:                    # đã gọi boss: nhiệm vụ cuối
            line1 = ("Hoàn thành: " if done else "Nhiệm vụ: ") + objective
            rows = [(line1, (140, 255, 160) if done else (255, 235, 140))]
        rows = [(t, c) for t, c in rows if t]
        if rows:                                         # nhiệm vụ nằm trong khung vàng
            tw = max(self.fonts[16].size(t)[0] for t, _ in rows)
            fw, fh = tw + 40, 22 * len(rows) + 12
            if small:
                self.draw_frame(pygame.Rect(w - 12 - fw, 46, fw, fh), False, 175, 6, 2)
            else:
                self.draw_frame(pygame.Rect(w // 2 - fw // 2, 2, fw, fh), False, 175, 6, 2)
            for n, (txt, col) in enumerate(rows):
                if small:
                    self.text(txt, 16, (w - 32, 52 + 22 * n), col, "topright")
                else:
                    self.text(txt, 16, (w // 2, 8 + 22 * n), col, "midtop")
        if self.boss and self.boss.alert and not self.boss.dead:
            self.draw_boss_bar(w)
        if self.mode == "play" and self.near_npc():
            sx = (self.npc.centerx - self.cam[0]) * tm.SCALE
            sy = (self.npc.top - self.cam[1]) * tm.SCALE - 6
            self.otext("E: nói chuyện", 16, (sx, sy), UI_GOLD_LIGHT, "midbottom")
        if self.hint_t > 0:                              # hướng dẫn phím: hiện ~10 giây đầu rồi mờ dần
            alpha = int(255 * min(1.0, self.hint_t / 2.0))
            font = self.fonts[14]
            msg = "J đánh nhanh  K đánh chậm  L bắn chưởng  B cửa hàng  E nói chuyện  G camera"
            for color, off in (((0, 0, 0), 1), ((190, 200, 220), 0)):
                img = font.render(msg, True, color)
                img.set_alpha(alpha)
                self.screen.blit(img, img.get_rect(topright=(w - 14 + off,
                                                             self.screen.get_height() - 22 + off)))

        if self.mode == "dialog":
            self.draw_dialog()
        elif self.mode == "shop":
            self.draw_shop()
        elif self.mode == "pause":
            self.draw_pause()
        elif self.mode == "dead":
            self.banner("THẤT BẠI", "Enter: chơi lại màn này", (230, 70, 70))
        elif self.mode == "clear":
            self.draw_clear(self.dt)
        self.draw_hud_buttons()

    # ------------------------------------------------ nút bấm trên màn hình
    def hud_buttons(self):
        """[(hình chữ nhật, nhãn, hành động)] tùy theo trạng thái."""
        w, h = self.screen.get_size()
        if self.mode == "play":
            return [(pygame.Rect(w - 14 - 38 * 2 - 8, 6, 38, 38), "", "shop"),
                    (pygame.Rect(w - 14 - 38, 6, 38, 38), "", "settings")]
        if self.mode in ("dead", "clear"):
            last = self.level + 1 >= len(self.paths)
            items = ([("Chơi tiếp", "next")]
                     if self.mode == "clear" and not last else []) + [
                ("Chơi lại", "replay"),
                ("Hoàn thành", "finish") if (self.mode == "clear" and last) else ("Về menu", "menu")]
            bw, bh, gap = 190, 48, 16
            x = (w - (bw * len(items) + gap * (len(items) - 1))) // 2
            by = int(h * 0.80) if self.mode == "clear" else h // 2 + 76
            return [(pygame.Rect(x + i * (bw + gap), by, bw, bh), label, action)
                    for i, (label, action) in enumerate(items)]
        return []

    def draw_boss_bar(self, w):
        b = self.boss
        ratio = max(0.0, b.hp / b.max_hp)
        self.boss_ghost = max(ratio, self.boss_ghost - 0.35 * self.dt)   # vạch trễ tụt dần
        rect = pygame.Rect(w // 2 - 190, BOSS_BAR_Y + 28, 380, 18)
        self.otext(b.cfg["name"].upper(), 16, (w // 2, BOSS_BAR_Y), UI_TITLE, "midtop")
        self.draw_frame(rect.inflate(16, 14), False, 235, 8, 3)
        pygame.draw.rect(self.screen, (20, 12, 28), rect)
        pygame.draw.rect(self.screen, (255, 236, 190),
                         (rect.x, rect.y, int(rect.w * self.boss_ghost), rect.h))
        if ratio < 0.25:                                     # sắp chết: đỏ nhấp nháy sáng/tối
            color = (255, 70, 60) if int(pygame.time.get_ticks() / 150) % 2 else (180, 25, 25)
        else:
            color = (215, 40, 40)                            # thanh máu boss màu đỏ
        fill = int(rect.w * ratio)
        pygame.draw.rect(self.screen, color, (rect.x, rect.y, fill, rect.h))
        if fill > 6:
            light = tuple(min(255, c + 70) for c in color)
            pygame.draw.rect(self.screen, light, (rect.x + 2, rect.y + 2, fill - 4, max(2, rect.h // 5)))
        pygame.draw.rect(self.screen, UI_GOLD, rect, 2)

    def draw_hud_buttons(self):
        mouse = pygame.mouse.get_pos()
        big = self.mode in ("dead", "clear")
        seconds = pygame.time.get_ticks() / 1000
        for rect, label, action in self.hud_buttons():
            hover = rect.collidepoint(mouse)
            if label:
                self.draw_plate_button(rect, label, hover, 20 if big else 14, seconds)
            else:
                self.draw_frame(rect, hover, 225, 7, 2)
                self.draw_icon(rect, action, hover)

    def draw_icon(self, rect, kind, hover=False):
        """Biểu tượng giỏ hàng (cửa hàng) và bánh răng (cài đặt) vẽ bằng hình, màu vàng."""
        s, white = self.screen, (255, 226, 150)
        cx, cy = rect.center
        if kind == "settings":
            for i in range(8):                                   # 8 răng
                a = math.radians(i * 45)
                pygame.draw.line(s, white, (cx + 8 * math.cos(a), cy + 8 * math.sin(a)),
                                 (cx + 13 * math.cos(a), cy + 13 * math.sin(a)), 5)
            pygame.draw.circle(s, white, (cx, cy), 10)
            pygame.draw.circle(s, UI_NAVY_SEL if hover else UI_NAVY, (cx, cy), 4)
        else:
            x, y = rect.x, rect.y
            pygame.draw.lines(s, white, False, [(x + 5, y + 9), (x + 10, y + 9), (x + 14, y + 25),
                                                (x + 31, y + 25)], 3)
            pygame.draw.polygon(s, white, [(x + 11, y + 13), (x + 33, y + 13),
                                           (x + 30, y + 22), (x + 14, y + 22)])
            pygame.draw.circle(s, white, (x + 17, y + 31), 3)
            pygame.draw.circle(s, white, (x + 28, y + 31), 3)

    def hud_click(self, pos):
        for rect, _, action in self.hud_buttons():
            if not rect.collidepoint(pos):
                continue
            self.sfx.play("click", min_gap=0.1)
            if action == "shop":
                self.mode, self.shop_msg = "shop", ""
            elif action == "settings":
                self.open_pause()
            elif action == "next" and self.level + 1 < len(self.paths):
                self.go(lambda: self.open_level(self.level + 1))
            elif action == "replay":
                self.go(lambda: self.open_level(self.level))
            elif action == "menu":
                self.to_menu("main")
            elif action == "finish":             # thắng màn cuối: bấm Hoàn thành -> bảng chọn màn
                self.to_menu("levels")
            return True
        return False

    def draw_gesture(self):
        """Khung camera nhỏ ở góc TRÊN PHẢI (có vẽ khung xương tay) + tên cử chỉ.
        Đặt ở trên để không bị taskbar che."""
        if not self.gesture:
            return
        w = self.screen.get_width()
        g = self.gesture
        x, y = w - 14, 78
        if not g.enabled:
            self.text("Camera: TẮT (bấm G để bật)", 14, (x, y), (200, 160, 160), "topright")
            return
        if not g.ok:      # chưa chạy được: hiện lý do ngay đây (tự xuống dòng)
            line, lines = "", []
            for word in ("Camera: " + g.status).split():
                if len(line) + len(word) > 34:
                    lines.append(line)
                    line = ""
                line += word + " "
            lines.append(line)
            for n, text in enumerate(lines[:6]):
                self.text(text, 14, (x, y + n * 18), (255, 200, 140), "topright")
            return
        shot = g.preview() if not g.window else None     # đang có cửa sổ camera riêng thì khỏi vẽ trong game
        if shot is not None:
            data, size = shot
            image = pygame.image.frombuffer(data, size, "RGB")
            if w < 1100:     # cửa sổ nhỏ thì khung camera cũng nhỏ lại
                image = pygame.transform.scale(image, (200, 150))
            box = image.get_rect(topright=(x, y))
            self.screen.blit(image, box)
            pygame.draw.rect(self.screen, (170, 190, 220), box, 2)
            y = box.bottom + 6
