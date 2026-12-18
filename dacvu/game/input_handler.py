"""Xử lý phím và cử chỉ."""
import pygame

import gesture
from dacvu.config import *
from dacvu.assets import *
from dacvu.weapon_fx import *
from dacvu.sound import *
from dacvu.maps.tiled_entities import *
from dacvu.input_keys import *
from dacvu.entities import *


class InputMixin:
    """Xử lý phím và cử chỉ."""

    def key(self, k):
        if self.mode == "menu":
            return self.menu_key(k)
        if self.mode == "pause":
            return self.pause_key(k)
        if k == pygame.K_ESCAPE:
            if self.mode in ("shop", "dialog"):
                self.mode = "play"
                return None
            if self.mode == "play":
                self.open_pause()
                return None
            self.to_menu("main")
            return None
        if k == pygame.K_F9:
            self.gold += 100
            return None
        if pygame.K_F1 <= k <= pygame.K_F3:
            self.open_level(k - pygame.K_F1)
            return None
        if k == pygame.K_F5:
            self.open_level(self.level)
            return None
        if k == pygame.K_g and self.gesture:
            self.gesture.enabled = not self.gesture.enabled
            return None
        if k == pygame.K_h and self.gesture:               # đổi vai hai tay nếu game nhận ngược
            self.gesture.swap = not self.gesture.swap
            p = self.player
            self.popup(p.rect.centerx, p.rect.top - 6, "Đã đổi vai hai tay", (255, 230, 150), 14)
            return None
        mode = self.mode
        if mode == "dialog":
            if k in (pygame.K_RETURN, pygame.K_e, pygame.K_SPACE):
                line, _ = self.dialog
                if not self.dlg_done:                # chữ còn đang hiện: bấm để hiện hết câu
                    self.dialog = (line, 1e9)
                    self.dlg_shown = (line, 10 ** 9)  # khỏi kêu tích một lượt
                elif line + 1 >= len(NPC_LINES[min(self.level, len(NPC_LINES) - 1)]):
                    self.mode = "play"
                else:
                    self.dialog = (line + 1, 0)
                    self.dlg_done = False
        elif mode == "shop":
            self.shop_key(k)
        elif mode == "dead":
            if k in (pygame.K_RETURN, pygame.K_r):
                self.go(lambda: self.open_level(self.level))
        elif mode == "clear":
            if k == pygame.K_RETURN:
                if self.level + 1 < len(self.paths):
                    self.go(lambda: self.open_level(self.level + 1))
                else:                                # hoàn thành màn cuối: về bảng chọn màn
                    self.to_menu("levels")
        elif mode == "play":
            p = self.player
            if k == pygame.K_j:
                self.auto_face()
                self.player_attack("punch")
            elif k == pygame.K_k:
                self.auto_face()
                self.player_attack("kick")
            elif k == SHOT_KEY:
                self.fire_shot()
            elif k in (pygame.K_SPACE, pygame.K_w, pygame.K_UP):
                self.jump = True
            elif k == pygame.K_b:
                self.mode, self.shop_msg = "shop", ""
            elif k == pygame.K_e and self.near_npc():
                self.mode, self.dialog = "dialog", (0, 0)
                self.dlg_done, self.dlg_shown = False, (-1, 0)
            elif pygame.K_1 <= k <= pygame.K_6:
                self.use_item(ITEMS[k - pygame.K_1][0])
        return None

    jump = False

    def read_gesture(self):
        """Lấy cử chỉ mới nhất. Ngoài lúc chơi: nắm tay = Enter (qua thoại, chơi lại...)."""
        if self.gesture and self.gesture.enabled:
            self.gesture.show_window()          # cửa sổ camera riêng (luồng chính)
        g = self.gesture.poll() if self.gesture and self.gesture.enabled else None
        self.gesture_state = g
        if g and self.mode == "menu":
            if self.menu_gesture(g) == "quit":
                self.want_quit = True
            return None
        if g and g.punch and self.mode in ("dialog", "dead", "clear"):
            self.key(pygame.K_RETURN)
            return None
        return g
