"""Cửa hàng."""
import pygame

from dacvu.config import *
from dacvu.assets import *
from dacvu.weapon_fx import *
from dacvu.sound import *
from dacvu.maps.tiled_entities import *
from dacvu.input_keys import *
from dacvu.entities import *


class ShopMixin:
    """Cửa hàng."""

    def shop_count(self):
        return len(ITEMS) if self.shop_tab == 0 else len(UPGRADES)

    def shop_switch(self, tab):
        if tab != self.shop_tab:
            self.shop_tab, self.shop_row, self.shop_msg = tab, 0, ""
            self.sfx.play("click", min_gap=0.1)

    def shop_buy(self):
        p = self.player
        if self.shop_tab == 0:
            key, name, _, price, _ = ITEMS[self.shop_row]
            if self.bag[key] >= self.bag_max():
                self.shop_msg = f"Đã mang tối đa {self.bag_max()} {name}"
            elif self.gold < price:
                self.shop_msg = "Không đủ vàng"
            else:
                self.gold -= price
                self.bag[key] += 1
                self.sfx.play("buy")
                self.shop_msg = f"Đã mua {name}"
        else:
            key, name = UPGRADES[self.shop_row][:2]
            price = self.upgrade_cost(key)
            if self.upgrades[key] >= UPGRADE_MAX:
                self.shop_msg = f"{name} đã đạt cấp tối đa"
            elif self.gold < price:
                self.shop_msg = f"Cần {price} vàng để nâng {name if name[:2] in ('HP', 'MP', 'DE') else name.lower()}"
            else:
                self.gold -= price
                self.upgrades[key] += 1
                if key == "hp":                       # nâng máu: tặng luôn phần máu tăng thêm
                    p.hp = min(self.max_hp(), p.hp + UPGRADE_HP)
                if key == "def":                      # nâng giáp: tặng luôn phần độ bền tăng thêm
                    p.armor_hp = min(self.armor_cap(), p.armor_hp + UPGRADE_ARMOR)
                if key == "mana":                     # nâng mana: tặng luôn phần mana tăng thêm
                    p.mana = min(self.mana_cap(), p.mana + UPGRADE_MANA)
                self.apply_upgrades()
                self.sfx.play("buy")
                self.shop_msg = f"Đã nâng {name if name[:2] in ('HP', 'MP', 'DE') else name.lower()} lên cấp {self.upgrades[key]}"
        self.save()

    def shop_key(self, k):
        rows = self.shop_count()
        if k in (pygame.K_b,):
            self.mode = "play"
        elif k in (pygame.K_UP, pygame.K_w):
            self.shop_row = (self.shop_row - 1) % rows
        elif k in (pygame.K_DOWN, pygame.K_s):
            self.shop_row = (self.shop_row + 1) % rows
        elif k in (pygame.K_LEFT, pygame.K_a):
            self.shop_switch(0)
        elif k in (pygame.K_RIGHT, pygame.K_d):
            self.shop_switch(1)
        elif k == pygame.K_TAB:
            self.shop_switch(1 - self.shop_tab)
        elif k in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self.shop_buy()

    def shop_rects(self):
        w, h = self.screen.get_size()
        box = pygame.Rect(w // 2 - 330, 70, 660, h - 140)
        return box, [pygame.Rect(box.x + 24, box.y + 84 + i * 54, box.w - 48, 48)
                     for i in range(self.shop_count())]

    def shop_tab_rects(self, box):
        tw = 190
        x0 = box.centerx - tw - 6
        return [pygame.Rect(x0, box.y + 48, tw, 28), pygame.Rect(x0 + tw + 12, box.y + 48, tw, 28)]

    def shop_click(self, pos):
        box, rects = self.shop_rects()
        if not box.collidepoint(pos):
            self.mode = "play"
            return
        for i, rect in enumerate(self.shop_tab_rects(box)):
            if rect.collidepoint(pos):
                self.shop_switch(i)
                return
        for i, rect in enumerate(rects):
            if rect.collidepoint(pos):
                self.shop_row = i
                self.shop_key(pygame.K_RETURN)

    def draw_shop(self):
        w, h = self.screen.get_size()
        box, rects = self.shop_rects()
        seconds = pygame.time.get_ticks() / 1000
        self.draw_frame(box, False, 240, 16, 4)
        self.otext("CỬA HÀNG", 28, (box.centerx, box.y + 10), UI_TITLE, "midtop")
        cx, cy = box.right - 110, box.y + 28
        pygame.draw.circle(self.screen, UI_GOLD_DARK, (cx, cy), 11)
        pygame.draw.circle(self.screen, (250, 205, 40), (cx, cy), 9)
        pygame.draw.circle(self.screen, (255, 240, 170), (cx - 3, cy - 3), 3)
        self.otext(str(self.gold), 20, (cx + 18, cy), UI_GOLD_LIGHT, "midleft")
        mouse = pygame.mouse.get_pos()
        for i, (rect, label) in enumerate(zip(self.shop_tab_rects(box), ("Vật phẩm", "Nâng cấp"))):
            on = i == self.shop_tab
            hover = rect.collidepoint(mouse)
            self.draw_frame(rect, on, 235 if on else 200, 6, 2)
            self.otext(label, 16, rect.center,
                       UI_GOLD_LIGHT if on else (UI_CREAM if hover else UI_CREAM_DIM), thick=1)
        if self.shop_tab == 0:
            for i, (row, r) in enumerate(zip(ITEMS, rects)):
                sel = i == self.shop_row
                self.draw_frame(r, sel, 235 if sel else 175, 6, 2, seconds)
                key, name, desc, price, color = row
                self.screen.blit(item_icon(key, color, 38), (r.x + 8, r.y + 5))
                self.otext(name, 20, (r.x + 58, r.y + 3), UI_GOLD_LIGHT if sel else UI_CREAM,
                           "topleft", thick=1)
                self.text(desc, 14, (r.x + 58, r.y + 28), UI_CREAM_DIM)
                self.otext(f"{price} vàng", 20, (r.right - 160, r.y + 12),
                           UI_GOLD_LIGHT if self.gold >= price else (235, 120, 110), "topleft", thick=1)
                self.text(f"có {self.bag[key]}/{self.bag_max()}", 14, (r.right - 16, r.y + 16),
                          UI_CREAM_DIM, "topright")
        else:
            for i, ((key, name, icon, color), r) in enumerate(zip(UPGRADES, rects)):
                sel = i == self.shop_row
                self.draw_frame(r, sel, 235 if sel else 175, 6, 2, seconds)
                lv, maxed = self.upgrades[key], self.upgrades[key] >= UPGRADE_MAX
                self.screen.blit(item_icon(icon, color, 38), (r.x + 8, r.y + 5))
                self.otext(name, 20, (r.x + 58, r.y + 3), UI_GOLD_LIGHT if sel else UI_CREAM,
                           "topleft", thick=1)
                for n in range(UPGRADE_MAX):                      # ô cấp độ
                    cell = pygame.Rect(r.x + 58 + n * 17, r.y + 31, 14, 8)
                    pygame.draw.rect(self.screen, color if n < lv else (40, 40, 46), cell)
                    pygame.draw.rect(self.screen, UI_GOLD_DARK, cell, 1)
                self.text("" if maxed else self.upgrade_text(key), 14,
                          (r.x + 58 + UPGRADE_MAX * 17 + 8, r.y + 27), UI_CREAM_DIM)
                if maxed:
                    self.otext("TỐI ĐA", 20, (r.right - 16, r.y + 12), (140, 245, 150), "topright", thick=1)
                else:
                    price = self.upgrade_cost(key)
                    self.otext(f"{price} vàng", 20, (r.right - 16, r.y + 12),
                               UI_GOLD_LIGHT if self.gold >= price else (235, 120, 110), "topright", thick=1)
        self.text(self.shop_msg, 16, (box.centerx, box.bottom - 56), (255, 214, 140), "midtop")
        self.text("Trái/Phải hoặc Tab: đổi mục   Lên/Xuống hoặc chuột: chọn   Enter hoặc bấm: mua   B/Esc: đóng",
                  14, (box.centerx, box.bottom - 28), UI_CREAM_DIM, "midtop")
