"""Chuyển cảnh mờ đen và cỡ cửa sổ."""
import pygame

from dacvu.maps import loader as tm
from dacvu.config import *
from dacvu.assets import *
from dacvu.weapon_fx import *
from dacvu.sound import *
from dacvu.maps.tiled_entities import *
from dacvu.input_keys import *
from dacvu.entities import *


class ScreenMixin:
    """Chuyển cảnh mờ đen và cỡ cửa sổ."""

    # ------------------------------------------------ vòng lặp
    # ------------------------------------------------ chuyển cảnh (mờ ra đen -> đổi cảnh -> mờ vào)
    def go(self, action):
        """Chạy action() sau khi màn hình mờ hẳn ra đen, rồi mờ vào cảnh mới. Đang chuyển thì bỏ qua."""
        if self.trans:
            return
        self.trans = {"phase": "out", "t": 0.0, "dur": FADE_OUT, "action": action}

    def to_menu(self, page="main"):
        self.go(lambda: (self.save(), self.enter_menu(page)))

    def resume_game(self):
        self.fit_window(self.width, self.height)
        keep = ("play", "dialog", "dead", "clear", "shop")
        self.mode = self.menu_prev_mode if self.menu_prev_mode in keep else "play"
        pygame.display.set_caption(f"Đặc vụ bóng đêm - {self.paths[self.level].name}")

    def veil(self, alpha):
        if alpha <= 0:
            return
        size = self.screen.get_size()
        v = self.__dict__.get("veil_surf")
        if v is None or v.get_size() != size:
            v = self.veil_surf = pygame.Surface(size)
            v.fill((0, 0, 0))
        v.set_alpha(min(255, int(255 * alpha)))
        self.screen.blit(v, (0, 0))

    def present(self, dt):
        """Cuối mỗi khung hình: phủ màn đen theo chuyển cảnh (nếu có) rồi hiện lên màn hình."""
        tr = self.trans
        if tr:
            tr["t"] += dt
            k = min(1.0, tr["t"] / tr["dur"])
            k = k * k * (3 - 2 * k)                  # vào/ra êm hai đầu
            if tr["phase"] == "out":
                self.veil(k)
                if tr["t"] >= tr["dur"]:
                    self.trans = None
                    self.fade = 0.0
                    if tr["action"]:
                        tr["action"]()
                    self.screen.fill((0, 0, 0))       # cảnh mới (có thể đổi cỡ cửa sổ): bắt đầu từ màn đen
                    if self.fade <= 0:                # màn chơi mới tự mờ vào bằng self.fade; còn lại thì mờ vào ở đây
                        self.trans = {"phase": "in", "t": 0.0, "dur": FADE_IN, "action": None}
            else:
                self.veil(1.0 - k)
                if tr["t"] >= tr["dur"]:
                    self.trans = None
        pygame.display.flip()

    # ------------------------------------------------ menu chính
    def fit_window(self, map_w, map_h):
        """Cửa sổ vừa khít map_w x map_h (nhân SCALE), không vượt quá màn hình."""
        size = (int(min(map_w, tm.VIEW_W) * tm.SCALE), int(min(map_h, tm.VIEW_H) * tm.SCALE))
        try:
            desk_w, desk_h = pygame.display.get_desktop_sizes()[0]
            size = (min(size[0], max(400, desk_w - 40)), min(size[1], max(300, desk_h - 140)))
        except Exception:
            pass
        size = (int(size[0] // tm.SCALE * tm.SCALE), int(size[1] // tm.SCALE * tm.SCALE))
        if self.screen is None or self.screen.get_size() != size:
            self.screen = pygame.display.set_mode(size)
        self.canvas = pygame.Surface((int(size[0] / tm.SCALE), int(size[1] / tm.SCALE)))
