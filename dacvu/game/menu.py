"""Menu chính, chọn nhân vật, cài đặt, hướng dẫn."""
import math
import random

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


class MenuMixin:
    """Menu chính, chọn nhân vật, cài đặt, hướng dẫn."""

    def load_menu_bg(self):
        if self.menu_bg is None:
            self.menu_bg = False
            path = HERE / MENU_BG
            if path.exists():
                try:
                    images, _, _, w, h = tm.load_map(path)
                    self.menu_bg = (images, w, h)
                except Exception as error:      # thiếu tileset...: dùng nền màu
                    print("[menu] không nạp được", MENU_BG, "-", error)
        return self.menu_bg

    def enter_menu(self, page="main"):
        self.music_pause(False)
        if self.mode != "menu":
            self.menu_prev_mode = self.mode
        self.mode = "menu"
        self.menu_page, self.menu_sel = page, 0
        bg = self.load_menu_bg()
        self.fit_window(*(bg[1:] if bg else (tm.VIEW_W, tm.VIEW_H)))
        pygame.display.set_caption("Đặc vụ bóng đêm")
        self.bring_to_front()

    # ======== BẢNG CHỌN MÀN + CHẤM SAO (kết thúc)

    def menu_items(self):
        page = self.menu_page
        if page == "levels":
            return [(f"Màn {i + 1} - {n}", f"lv{i}") for i, n in enumerate(LEVEL_NAMES)] + [("Quay lại", "back")]
        if page == "skins":
            return [(c["name"] + ("   - đang dùng" if i == self.char else ""), f"pick{i}")
                    for i, c in enumerate(CHARS)] + [("Quay lại", "back")]
        if page == "settings":
            cam = "Bật" if (self.gesture and self.gesture.enabled) else "Tắt"
            return [("Âm lượng", "volume"), (f"Điều khiển bằng camera: {cam}", "camera"),
                    ("Quay lại", "back")]
        if page == "howto":
            return [("Quay lại", "back")]
        if page == "story":
            return [("Quay Lại", "back"), ("Vào Trận", "enter")]
        return [("Chơi tiếp" if self.all_done else ("Tiếp tục" if self.started else "Bắt đầu"), "play"),
                ("Chọn màn", "levels"), ("Chọn nhân vật", "skins"),
                ("Hướng dẫn chơi", "howto"),
                ("Cài đặt", "settings"), ("Thoát", "quit")]

    def menu_rects(self):
        w, h = self.screen.get_size()
        items = self.menu_items()
        if self.menu_page == "levels":                       # 3 thẻ + nút Quay lại
            cards, back = self.levels_layout()
            return cards + [back]
        if self.menu_page == "story":                        # hai nút ở hai góc dưới bảng cốt truyện
            panel = self.story_panel()
            bw, bh = min(190, panel.w // 3), 46
            return [pygame.Rect(panel.x + 26, panel.bottom - bh - 20, bw, bh),
                    pygame.Rect(panel.right - bw - 26, panel.bottom - bh - 20, bw, bh)]
        bw, bh, gap = min(440, w - 60), 54, 14
        if self.menu_page == "howto":
            return [pygame.Rect((w - bw) // 2, h - 86, bw, bh)]
        top = int(h * 0.36) if self.menu_page != "main" else int(h * 0.29)
        room = h - 44 - top                      # chừa chỗ dòng hướng dẫn phím ở đáy
        if len(items) * (bh + gap) - gap > room:   # nhiều nút: thu nhỏ cho vừa khung
            gap = 10
            bh = max(36, min(bh, (room + gap) // len(items) - gap))
        return [pygame.Rect((w - bw) // 2, top + i * (bh + gap), bw, bh)
                for i in range(len(items))]

    def menu_activate(self, action):
        self.sfx.play("click", min_gap=0.1)
        if action == "play":
            if self.started and not self.all_done:
                self.go(self.resume_game)
            else:                                # bắt đầu mới: hiện cốt truyện trước, bấm "Vào Trận" mới chơi
                self.menu_page, self.menu_sel = "story", 1
        elif action == "enter":
            self.started = True
            if self.all_done:                    # đã chơi xong tất cả màn: chơi tiếp thì bắt đầu lại từ màn 1
                self.go(lambda: self.open_level(0))
            else:
                self.go(lambda: self.open_level(self.level))
        elif action.startswith("lv"):
            self.started = True
            self.go(lambda n=int(action[2:]): self.open_level(n))
        elif action.startswith("pick"):
            old_hp, old_mp = self.max_hp(), self.mana_cap()
            self.char = int(action[4:])
            if getattr(self, "player", None):
                pl = self.player
                ratio_hp, ratio_mp = pl.hp / max(1, old_hp), pl.mana / max(1, old_mp)
                pl.char = self.char                     # đổi nhân vật: giữ nguyên tỉ lệ máu và MP
                self.apply_upgrades()
                pl.hp = max(1, round(ratio_hp * self.max_hp())) if pl.hp > 0 else 0
                pl.mana = min(pl.mana_max, ratio_mp * pl.mana_max)
            self.save()
        elif action in ("levels", "howto", "settings", "skins"):
            self.menu_page, self.menu_sel = action, 0
        elif action == "back":
            self.menu_page, self.menu_sel = "main", 0
        elif action == "camera":
            if self.gesture:
                self.gesture.enabled = not self.gesture.enabled
        elif action == "quit":
            return "quit"
        return None

    def menu_key(self, k):
        items = self.menu_items()
        action = items[min(self.menu_sel, len(items) - 1)][1]
        if self.menu_page == "story":                        # hai nút nằm ngang: trái/phải để chọn
            k = {pygame.K_LEFT: pygame.K_UP, pygame.K_a: pygame.K_UP,
                 pygame.K_RIGHT: pygame.K_DOWN, pygame.K_d: pygame.K_DOWN}.get(k, k)
        if self.menu_page == "levels" and k in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN,
                                               pygame.K_a, pygame.K_d, pygame.K_w, pygame.K_s):
            self.levels_nav(k)
            return None
        if k in (pygame.K_UP, pygame.K_w):
            self.menu_sel = (self.menu_sel - 1) % len(items)
        elif k in (pygame.K_DOWN, pygame.K_s):
            self.menu_sel = (self.menu_sel + 1) % len(items)
        elif k in (pygame.K_LEFT, pygame.K_a) and action == "volume":
            self.set_volume(self.volume - 1)
        elif k in (pygame.K_RIGHT, pygame.K_d) and action == "volume":
            self.set_volume(self.volume + 1)
        elif k in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            return self.menu_activate(action)
        elif k == pygame.K_ESCAPE:
            if self.menu_page != "main":
                return self.menu_activate("back")
            if self.started:
                return self.menu_activate("play")
        elif k == pygame.K_g and self.gesture:
            self.gesture.enabled = not self.gesture.enabled
        elif k == pygame.K_h and self.gesture:
            self.gesture.swap = not self.gesture.swap
        return None

    def menu_mouse(self, event):
        items, rects = self.menu_items(), self.menu_rects()
        for i, rect in enumerate(rects):
            if not rect.collidepoint(event.pos):
                continue
            action = items[i][1]
            if event.type == pygame.MOUSEMOTION:
                self.menu_sel = i
            elif event.button == 1:
                self.menu_sel = i
                if action == "volume":
                    self.volume_from_mouse(rect, event.pos[0])
                else:
                    return self.menu_activate(action)
        if (event.type == pygame.MOUSEMOTION and event.buttons[0]
                and items[min(self.menu_sel, len(items) - 1)][1] == "volume"):
            self.volume_from_mouse(rects[self.menu_sel], event.pos[0])
        return None

    def volume_from_mouse(self, rect, x):
        left, right = rect.x + int(rect.w * 0.42), rect.right - 70
        if left - 10 <= x <= right + 10:
            self.set_volume(round(10 * (x - left) / max(1, right - left)))

    def menu_gesture(self, g):
        """Tay phải xoay trái/phải = lên/xuống. Tay trái: ngón cái = chọn, ngón trỏ = quay lại."""
        now = pygame.time.get_ticks()
        if now - self.menu_last_gesture < 450:
            return None
        items = self.menu_items()
        if g.move:
            self.menu_sel = (self.menu_sel + g.move) % len(items)
        elif g.kick:
            self.menu_activate("back") if self.menu_page != "main" else None
        elif g.punch:
            self.menu_last_gesture = now
            return self.menu_activate(items[min(self.menu_sel, len(items) - 1)][1])
        else:
            return None
        self.menu_last_gesture = now
        return None

    def draw_menu(self, dt):
        screen, canvas = self.screen, self.canvas
        w, h = screen.get_size()
        seconds = pygame.time.get_ticks() / 1000
        bg = self.menu_bg
        if bg:
            images, map_w, map_h = bg
            cam_x, cam_y = max(0, (map_w - canvas.get_width()) // 2), max(0, (map_h - canvas.get_height()) // 2)
            canvas.fill((0, 0, 0))
            dark = (1 - math.cos(seconds * 2 * math.pi / tm.GLOW_PERIOD)) / 2
            for image, speed, kind in images:
                if kind in ("lava", "smoke", "chain"):
                    image.draw(canvas, cam_x, cam_y, seconds, dt)
                    continue
                if kind == "glow":
                    image.set_alpha(int(dark * 255))
                if speed:
                    shift = int(seconds * speed) % map_w
                    canvas.blit(image, (-cam_x - shift, -cam_y))
                    canvas.blit(image, (-cam_x - shift + map_w, -cam_y))
                else:
                    canvas.blit(image, (-cam_x, -cam_y))
        else:
            for y in range(canvas.get_height()):
                k = y / canvas.get_height()
                pygame.draw.line(canvas, (int(70 - 40 * k), int(34 - 14 * k), int(24 + 10 * k)),
                                 (0, y), (canvas.get_width(), y))
        # camera trôi chậm: phóng nhẹ + lia qua lại như đang quay phim cảnh căn cứ
        cw, ch = canvas.get_size()
        zoom = 1.07 + 0.02 * math.sin(seconds * 0.23)
        sw, sh = int(cw / zoom), int(ch / zoom)
        ox = int((cw - sw) / 2 * (1 + math.sin(seconds * 0.17)))
        oy = int((ch - sh) / 2 * (1 + 0.6 * math.sin(seconds * 0.11 + 1.3)))
        pygame.transform.scale(canvas.subsurface((ox, oy, sw, sh)), (w, h), screen)
        # tàn lửa / bụi sáng bay lên
        fx = self.menu_fx = getattr(self, "menu_fx", [])
        if len(fx) < 60 and random.random() < dt * 22:
            fx.append([random.uniform(0, w), h + 6, random.uniform(-14, 14),
                       random.uniform(-70, -30), random.uniform(0, 6.3), random.choice((2, 2, 3, 4))])
        for s in fx:
            s[0] += (s[2] + math.sin(seconds * 1.5 + s[4]) * 12) * dt
            s[1] += s[3] * dt
        fx[:] = [s for s in fx if s[1] > -10]
        shade = pygame.Surface((w, h), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 70))
        screen.blit(shade, (0, 0))
        for x, y, _, _, phase, size in fx:
            glow = 0.55 + 0.45 * math.sin(seconds * 4 + phase)
            pygame.draw.circle(screen, (int(255 * glow), int(150 * glow), int(50 * glow)),
                               (int(x), int(y)), size)
        vig = getattr(self, "menu_vig", None)
        if vig is None or vig.get_size() != (w, h):         # viền tối mềm quanh khung hình
            vig = self.menu_vig = pygame.Surface((w, h), pygame.SRCALPHA)
            for i in range(48):
                pygame.draw.rect(vig, (0, 0, 0, int(150 * (1 - i / 48) ** 2)),
                                 (i * 4, i * 3, w - i * 8, h - i * 6), 4)
        screen.blit(vig, (0, 0))

        if self.menu_page == "levels":
            self.draw_levels(dt, seconds)
            self.text("← → chọn màn   Enter vào chơi   Esc quay lại   |   chuột: bấm vào thẻ", 14,
                      (w // 2, h - 18), (210, 215, 230), "center")
            self.draw_gesture()
            self.present(dt)
            return
        if self.menu_page == "story":
            self.draw_story(seconds)
            self.text("← → chọn   Enter xác nhận   Esc quay lại   |   chuột: bấm trực tiếp", 14,
                      (w // 2, h - 10), (210, 215, 230), "center")
            self.draw_gesture()
            self.present(dt)
            return
        self.draw_game_title(int(h * 0.15), MENU_SUB)
        titles = {"levels": "CHỌN MÀN", "settings": "CÀI ĐẶT", "howto": "HƯỚNG DẪN CHƠI",
                  "skins": "CHỌN NHÂN VẬT"}
        if self.menu_page in titles:
            self.draw_scroll(w // 2, int(h * 0.30), titles[self.menu_page])

        items, rects = self.menu_items(), self.menu_rects()
        if self.menu_page == "skins":                      # xem trước nhân vật đang trỏ tới
            idx = self.menu_sel if self.menu_sel < len(CHARS) else self.char
            art = SKIN_ART[idx] if idx < len(SKIN_ART) else PLAYER_ART
            frames = anim_frames(art, "idle") or anim_frames(PLAYER_ART, "idle")
            left = rects[0].right + 16
            box = pygame.Rect(left, int(h * 0.30), min(230, w - left - 16), 330)
            if box.w >= 150:
                self.draw_frame(box, False, 225, 12, 4)
                if frames:
                    image = frames[int(seconds * 8) % len(frames)]
                    screen.set_clip(box.inflate(-6, -6))          # ảnh rộng (có kiếm) không tràn ra ngoài khung
                    blit_sprite(screen, image, art, box.centerx, box.bottom - 48,
                                ART_FACES_LEFT, 4.0 if art == PLAYER_ART else 2.8)
                    screen.set_clip(None)
                c = CHARS[idx]
                self.otext(c["name"], 20, (box.centerx, box.y + 22), UI_TITLE)
                for n, (label, value) in enumerate((
                        ("Sát thương", f"{round(c['power'] * 100)}%"),
                        ("Máu tối đa", f"{round(c['hp'] * 100)}%"),
                        ("MP tối đa", f"{round(c['mana'] * 100)}%"),
                        ("Giáp", f"giảm {round(c['armor'] * 100)}%" if c["armor"] else "chuẩn"))):
                    self.text(label, 14, (box.x + 16, box.y + 50 + n * 20), UI_CREAM_DIM)
                    self.text(value, 14, (box.right - 16, box.y + 50 + n * 20), UI_GOLD_LIGHT, "topright")
        if self.menu_page == "howto":
            panel = pygame.Rect(int(w * 0.07), int(h * 0.36), int(w * 0.86), h - int(h * 0.36) - 110)
            self.draw_frame(panel, False, 232, 14, 4)
            lines = [
                "Nhiệm vụ: diệt đủ quái thì chỉ huy (boss) xuất hiện, hạ hắn để qua màn.",
                "TAY PHẢI (đi): xòe tay rồi xoay sang bên nào đi bên đó | xòe thẳng = đứng yên | nắm tay = nhảy.",
                "TAY TRÁI: ngón trỏ = đánh chậm K | ngón cái = đánh nhanh J | trỏ + giữa = bắn chưởng.",
                "TAY TRÁI: giữa + áp út + út = hồi HP | ngón út = hồi MP | trỏ + út = hồi giáp | nắm tay = nghỉ.",
                "Phím: A/D đi, Space nhảy, J đánh nhanh, K đánh chậm, L bắn chưởng, 1-6 dùng vật phẩm.",
                "E nói chuyện | B cửa hàng | Esc: menu | G: bật/tắt camera | H: đổi vai hai tay | F5: chơi lại màn.",
            ]
            y = panel.y + 18
            for line in lines:
                pygame.draw.polygon(screen, UI_GOLD, [(panel.x + 22, y + 10), (panel.x + 28, y + 4),
                                                      (panel.x + 34, y + 10), (panel.x + 28, y + 16)])
                for part in self.wrap(line, 16, panel.w - 80):
                    self.text(part, 16, (panel.x + 46, y), UI_CREAM)
                    y += 22
                y += 8
        for i, ((label, action), rect) in enumerate(zip(items, rects)):
            self.draw_menu_button(rect, label, action, i == self.menu_sel, seconds,
                                  28 if action != "camera" else 20)
        hint = "↑ ↓ chọn   Enter xác nhận   Esc quay lại   |   chuột: bấm trực tiếp"
        self.text(hint, 14, (w // 2, h - 18), (210, 215, 230), "center")
        self.draw_gesture()
        self.present(dt)
