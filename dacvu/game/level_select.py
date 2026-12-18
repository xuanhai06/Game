"""Chọn màn, chấm sao và bảng kết quả qua màn."""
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


class LevelSelectMixin:
    """Chọn màn, chấm sao và bảng kết quả qua màn."""

    # ======== BẢNG CHỌN MÀN + CHẤM SAO (bắt đầu)
    def finish_level(self):
        """Chấm sao và trao thưởng. Gọi đúng một lần lúc chuyển sang màn "thắng"."""
        if self.level + 1 >= len(self.paths):
            self.all_done = True         # đã thắng màn cuối = chơi xong tất cả màn
        p = self.player
        ratio = max(0.0, min(1.0, p.hp / self.max_hp()))
        stars = 1
        if ratio >= STAR_HP_RATIO:
            stars = 2
            if self.best_combo >= STAR_COMBO:
                stars = 3
        while len(self.stars) <= self.level:
            self.stars.append(0)
        old = self.stars[self.level]
        first = old == 0
        gold = STAR_GOLD[stars - 1] * (STAR_FIRST_MULT if first else 1)
        item = None
        if stars == 3:                                     # 3 sao: tặng 1 vật phẩm ngẫu nhiên (nếu túi chưa đầy)
            pool = [it for it in ITEMS if self.bag[it[0]] < self.bag_max()]
            if pool:
                item = random.choice(pool)
                self.bag[item[0]] += 1
        self.gold += gold
        self.stars[self.level] = max(old, stars)
        self.result = dict(stars=stars, ratio=ratio, combo=self.best_combo, gold=gold,
                           first=first, item=item[1] if item else None,
                           improved=old > 0 and stars > old)
        self.clear_anim, self.clear_stars_shown = 0.0, 0
        self.save()

    def draw_star(self, cx, cy, radius, filled=True):
        pts = []
        for k in range(10):
            ang = -math.pi / 2 + k * math.pi / 5
            rr = radius if k % 2 == 0 else radius * 0.46
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        edge = max(1, int(radius / 9))
        if filled:
            pygame.draw.polygon(self.screen, (255, 205, 60), pts)
            inner = [(cx + (x - cx) * 0.55, cy + (y - cy) * 0.55 - radius * 0.06) for x, y in pts]
            pygame.draw.polygon(self.screen, (255, 238, 160), inner)
            pygame.draw.polygon(self.screen, (150, 92, 18), pts, edge)
        else:
            pygame.draw.polygon(self.screen, (44, 50, 66), pts)
            pygame.draw.polygon(self.screen, (92, 100, 122), pts, edge)

    def draw_shuriken(self, cx, cy, radius):
        pts = []
        for k in range(8):
            ang = k * math.pi / 4 + math.pi / 8
            rr = radius if k % 2 == 0 else radius * 0.38
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        pygame.draw.polygon(self.screen, (172, 178, 192), pts)
        pygame.draw.polygon(self.screen, (58, 64, 80), pts, 2)
        pygame.draw.circle(self.screen, (40, 46, 60), (int(cx), int(cy)), max(2, int(radius * 0.22)))

    def level_thumb(self, index, size):
        """Ảnh cảnh của thẻ màn, co về đúng cỡ. Thiếu file thì vẽ nền chuyển màu tạm."""
        cache = self.__dict__.setdefault("thumb_cache", {})
        key = (index, size)
        if key not in cache:
            surf = None
            name = LEVEL_THUMBS[index] if index < len(LEVEL_THUMBS) else None
            path = find_ui_file(name) if name else None
            if path is None:
                print(f"[giao diện] thiếu ảnh {name} trong thư mục \"Giao Dien\"")
            else:
                try:
                    surf = pygame.transform.scale(pygame.image.load(str(path)).convert(), size)
                except Exception as err:
                    print(f"[giao diện] không nạp được {name}: {err}")
            if surf is None:
                surf = pygame.Surface(size)
                top, bottom = ((70, 80, 100), (24, 28, 40))
                for y in range(size[1]):
                    k = y / max(1, size[1] - 1)
                    pygame.draw.line(surf, tuple(int(top[c] * (1 - k) + bottom[c] * k) for c in range(3)),
                                     (0, y), (size[0], y))
            cache[key] = surf
        return cache[key]

    def levels_layout(self):
        """(3 hình chữ nhật thẻ màn, nút Quay lại) theo cỡ cửa sổ hiện tại."""
        w, h = self.screen.get_size()
        gap = max(14, int(w * 0.028))
        margin = max(30, int(w * 0.05))
        cw = max(150, min(290, (w - 2 * margin - 2 * gap) // 3))
        ch = int(cw * 1.04)
        x0 = (w - (3 * cw + 2 * gap)) // 2
        top = int(h * 0.30)
        cards = [pygame.Rect(x0 + i * (cw + gap), top, cw, ch) for i in range(3)]
        return cards, pygame.Rect(22, h - 82, 150, 46)

    def levels_nav(self, k):
        """Phím mũi tên / A D W S trên màn chọn màn: trái-phải đổi thẻ, xuống = Quay lại, lên = về thẻ cũ."""
        n = 3
        sel = self.menu_sel
        if k in (pygame.K_LEFT, pygame.K_a):
            sel = (sel - 1) % n if sel < n else n - 1
        elif k in (pygame.K_RIGHT, pygame.K_d):
            sel = (sel + 1) % n if sel < n else 0
        elif k in (pygame.K_DOWN, pygame.K_s):
            if sel < n:
                self.menu_card = sel
                sel = n
        elif sel >= n:
            sel = getattr(self, "menu_card", 0)
        self.menu_sel = sel

    def draw_level_card(self, rect, i, selected, lift, seconds):
        s = self.screen
        gold, gold_dark = (232, 178, 64), (118, 80, 28)
        r = rect.move(0, -int(lift))
        if selected:                                              # quầng sáng vàng nhấp nhô
            pulse = 0.7 + 0.3 * math.sin(seconds * 5)
            glow = pygame.Surface((r.w + 90, r.h + 90), pygame.SRCALPHA)
            base = pygame.Rect(45, 45, r.w, r.h)
            for k in range(1, 23):
                pygame.draw.rect(glow, (255, 190, 70, int(150 * pulse * (1 - k / 23) ** 2)),
                                 base.inflate(k * 2, k * 2), 2)
            s.blit(glow, (r.x - 45, r.y - 45))
        pygame.draw.rect(s, (30, 38, 54), r)
        pygame.draw.rect(s, gold_dark, r, 4)
        pygame.draw.rect(s, (255, 214, 110) if selected else gold, r.inflate(-4, -4), 2)
        for cx, cy in ((r.left, r.top), (r.right, r.top), (r.left, r.bottom), (r.right, r.bottom)):
            plate = pygame.Rect(cx - 8, cy - 8, 16, 16)           # góc kim loại
            pygame.draw.rect(s, (86, 92, 108), plate)
            pygame.draw.rect(s, gold, plate, 2)
            pygame.draw.circle(s, (20, 24, 34), (cx, cy), 2)
        pad = max(10, r.w // 16)
        tw = r.w - 2 * pad
        thumb = pygame.Rect(r.x + pad, r.y + pad, tw, int(tw / 1.49))
        s.blit(self.level_thumb(i, thumb.size), thumb.topleft)
        if not selected:                                          # thẻ không chọn tối nhẹ cho thẻ chọn nổi bật
            dim = pygame.Surface(thumb.size, pygame.SRCALPHA)
            dim.fill((0, 0, 0, 60))
            s.blit(dim, thumb.topleft)
        pygame.draw.rect(s, gold, thumb.inflate(6, 6), 3)
        # băng "MÀN n" có phi tiêu hai đầu
        rbw, rbh = int(r.w * 0.56), max(30, int(r.h * 0.14))
        rb = pygame.Rect(r.centerx - rbw // 2, thumb.bottom + 12, rbw, rbh)
        for sign in (-1, 1):
            sx = r.centerx + sign * (r.w // 2 - pad - 8)
            pygame.draw.line(s, (150, 112, 60), (r.centerx + sign * (rb.w // 2), rb.centery),
                             (sx, rb.centery), 3)
            self.draw_shuriken(sx, rb.centery, 15)
        pygame.draw.rect(s, (226, 205, 160), rb)
        pygame.draw.rect(s, (110, 80, 40), rb, 2)
        self.text(f"MÀN {i + 1}", 20, rb.center, (62, 40, 16), "center", shadow=False)
        name_y = rb.bottom + (r.bottom - rb.bottom) // 2
        self.text(LEVEL_NAMES[i], 20, (r.centerx, name_y),
                  (255, 255, 255) if selected else (205, 212, 226), "center")
        sr = max(14, int(r.w * 0.085))                            # ba ngôi sao gác trên mép thẻ
        sp = int(sr * 2.45)
        earned = self.stars[i] if i < len(self.stars) else 0
        for j in range(3):
            self.draw_star(r.centerx + (j - 1) * sp, r.y - 2 - (int(sr * 0.45) if j == 1 else 0),
                           sr, j < earned)

    def draw_levels(self, dt, seconds):
        """Màn chọn màn: tiêu đề, 3 thẻ có sao, nút Quay lại, băng CHỌN MÀN CHƠI."""
        s = self.screen
        w, h = s.get_size()
        cards, back = self.levels_layout()
        lift = self.__dict__.setdefault("card_lift", [0.0, 0.0, 0.0])
        for i in range(3):                                        # thẻ được chọn nhấc lên mượt
            lift[i] += ((10.0 if self.menu_sel == i else 0.0) - lift[i]) * min(1.0, dt * 14)
        self.draw_game_title(int(h * 0.105))
        for i, rect in enumerate(cards):                          # thẻ được chọn vẽ sau cùng để quầng sáng nằm trên
            if i != self.menu_sel:
                self.draw_level_card(rect, i, False, lift[i], seconds)
        if self.menu_sel < 3:
            self.draw_level_card(cards[self.menu_sel], self.menu_sel, True, lift[self.menu_sel], seconds)
        self.draw_plate_button(back, "QUAY LẠI", self.menu_sel == 3, 20, seconds)
        self.draw_scroll(w // 2, back.centery, "CHỌN MÀN CHƠI")

    def draw_clear(self, dt):
        """Bảng kết quả khi qua màn: sao hiện từng ngôi, điều kiện, vàng và vật phẩm thưởng."""
        s = self.screen
        w, h = s.get_size()
        res = self.result or dict(stars=1, ratio=1.0, combo=self.best_combo, gold=0,
                                  first=False, item=None, improved=False)
        shade = pygame.Surface((w, h), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 165))
        s.blit(shade, (0, 0))
        self.clear_anim = t = self.clear_anim + dt
        last = self.level + 1 >= len(self.paths)
        fw = min(620, w - 40)
        top, bottom = int(h * 0.035), int(h * 0.78)
        frame = pygame.Rect((w - fw) // 2, top, fw, bottom - top)
        self.draw_frame(frame, False, 238, 16, 4)
        self.otext("HOÀN THÀNH NHIỆM VỤ" if last else "QUA MÀN!", 44, (w // 2, int(h * 0.13)), UI_TITLE)
        if last:                                     # kết thúc game: lời chúc + tổng sao
            total = sum(self.stars) if self.stars else 0
            self.otext(f"Chúc mừng đặc vụ! Căn cứ địch đã bị hạ.   Tổng sao: {total}/{3 * len(self.stars)}",
                       16, (w // 2, int(h * 0.13) + 34), UI_CREAM, thick=1)
        radius = max(22, min(44, int(h * 0.072)))
        cy = int(h * 0.325)
        if res["improved"]:
            self.otext("KỶ LỤC SAO MỚI!", 16, (w // 2, cy - radius - 22), UI_GOLD_LIGHT, thick=1)
        for i in range(3):
            cx = w // 2 + (i - 1) * int(radius * 2.7)
            cyi = cy - (int(radius * 0.35) if i == 1 else 0)
            appear = 0.5 + 0.5 * i
            if i < res["stars"] and t >= appear:
                k = min(1.0, (t - appear) / 0.35)
                self.draw_star(cx, cyi, radius * (0.3 + 0.7 * k + 0.35 * math.sin(k * math.pi)), True)
                if self.clear_stars_shown < i + 1:
                    self.clear_stars_shown = i + 1
                    self.sfx.play("coin", min_gap=0.0)
            else:
                self.draw_star(cx, cyi, radius, False)
        sep = int(h * 0.45)                                   # đường kẻ vàng ngăn sao và điều kiện
        pygame.draw.line(s, UI_GOLD_DARK, (frame.x + 40, sep), (frame.right - 40, sep), 2)
        pygame.draw.polygon(s, UI_GOLD, [(w // 2, sep - 6), (w // 2 + 6, sep),
                                         (w // 2, sep + 6), (w // 2 - 6, sep)], 2)
        pct = int(res["ratio"] * 100)
        rows = [(True, "Qua màn  (1 sao)"),
                (res["ratio"] >= STAR_HP_RATIO,
                 f"Còn từ {int(STAR_HP_RATIO * 100)}% máu: hiện còn {pct}%  (2 sao)"),
                (res["stars"] >= 3, f"Combo từ {STAR_COMBO} đòn: cao nhất {res['combo']}  (3 sao)")]
        y, x0 = int(h * 0.49), w // 2 - 190
        for ok, label in rows:
            pygame.draw.circle(s, (110, 230, 130) if ok else (90, 98, 118), (x0, y + 12), 9, 0 if ok else 2)
            if ok:
                pygame.draw.lines(s, (18, 50, 26), False, [(x0 - 4, y + 12), (x0 - 1, y + 15), (x0 + 5, y + 8)], 2)
            self.text(label, 20, (x0 + 22, y), UI_CREAM if ok else (140, 132, 112))
            y += 30
        y += 10
        pygame.draw.line(s, UI_GOLD_DARK, (frame.x + 40, y - 4), (frame.right - 40, y - 4), 2)
        gold_text = f"Thưởng: +{res['gold']} vàng" + ("  (gấp đôi lần đầu)" if res["first"] else "")
        self.otext(gold_text, 20, (w // 2, y + 12), UI_GOLD_LIGHT)
        if res["item"]:
            self.text(f"Nhận thêm: {res['item']}", 20, (w // 2, y + 42), (150, 235, 255), "center")
        self.text("Enter: " + ("hoàn thành, về bảng chọn màn" if last else "sang màn tiếp theo"), 14,
                  (w // 2, int(h * 0.80) + 48 + 22), UI_CREAM_DIM, "center")
