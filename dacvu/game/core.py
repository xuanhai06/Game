"""Lớp Game: ghép các mixin lại, giữ vòng lặp chính."""
import os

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
from dacvu.game.save import SaveMixin
from dacvu.game.level_loader import LevelLoaderMixin
from dacvu.game.effects import EffectsMixin
from dacvu.game.drops import DropsMixin
from dacvu.game.combat import CombatMixin
from dacvu.game.spawner import SpawnerMixin
from dacvu.game.dialog import DialogMixin
from dacvu.game.audio import AudioMixin
from dacvu.game.screen import ScreenMixin
from dacvu.game.menu import MenuMixin
from dacvu.game.story_ui import StoryUIMixin
from dacvu.game.level_select import LevelSelectMixin
from dacvu.game.ui_widgets import UIWidgetsMixin
from dacvu.game.input_handler import InputMixin
from dacvu.game.shop import ShopMixin
from dacvu.game.update import UpdateMixin
from dacvu.game.render import RenderMixin
from dacvu.game.hud import HudMixin
from dacvu.game.pause import PauseMixin


class Game(
        SaveMixin,
        LevelLoaderMixin,
        EffectsMixin,
        DropsMixin,
        CombatMixin,
        SpawnerMixin,
        DialogMixin,
        AudioMixin,
        ScreenMixin,
        MenuMixin,
        StoryUIMixin,
        LevelSelectMixin,
        UIWidgetsMixin,
        InputMixin,
        ShopMixin,
        UpdateMixin,
        RenderMixin,
        HudMixin,
        PauseMixin):
    """Vòng lặp chính; mọi tính năng nằm trong các mixin ở dacvu/game/."""

    def __init__(self, level, use_camera=True, show_menu=False):
        tm.SCALE = WINDOW_SCALE          # cỡ cửa sổ lấy từ dacvu/config/display.py
        try:
            pygame.mixer.pre_init(44100, -16, 2, 512)     # độ trễ thấp để tiếng chém/nhảy khớp hình
        except Exception:
            pass
        pygame.init()
        pygame.display.set_mode((1, 1))
        # font đi kèm game (thư mục fonts/) có đủ dấu tiếng Việt; không có thì dùng font hệ thống
        def load_font(size):
            bold = size > 16
            path = HERE / "fonts" / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
            if path.exists():
                return pygame.font.Font(str(path), size)
            return pygame.font.SysFont(["segoeui", "arial", "dejavusans", "freesans"],
                                       size, bold=bold)
        self.fonts = {size: load_font(size) for size in (14, 16, 20, 28, 44)}
        self.paths = [HERE / name for name in tm.MAPS]
        self.load_save()
        self.clock = pygame.time.Clock()
        self.level = level
        self.mode = "play"
        self.shop_row, self.shop_msg, self.shop_tab = 0, "", 0     # shop_tab: 0 vật phẩm, 1 nâng cấp
        self.screen = None
        self.gesture = gesture.GestureController() if use_camera else None
        self.gesture_state = None
        self.menu_bg, self.menu_page, self.menu_sel = None, "main", 0
        self.menu_prev_mode, self.menu_last_gesture = "play", 0
        self.started = not show_menu
        self.all_done = False            # True khi đã thắng màn cuối: nút "Chơi tiếp" ở menu sẽ quay lại màn 1
        self.want_quit = False
        self.trans = None                # chuyển cảnh đang chạy: {"phase", "t", "dur", "action"}
        self.dlg_done, self.dlg_shown = False, (-1, 0)
        self.sfx = SoundBank()
        self.start_music()
        self.open_level(level)
        if show_menu:
            self.enter_menu()
            self.trans = {"phase": "in", "t": 0.0, "dur": 0.7, "action": None}   # vào game: menu hiện dần

    def run(self):
        self.bring_to_front()
        while True:
            dt = min(self.clock.tick(60) / 1000, 1 / 30)
            for event in pygame.event.get():
                if (self.trans and self.trans["phase"] == "out"
                        and event.type != pygame.QUIT):      # đang mờ ra đen: bỏ qua bấm phím / chuột
                    continue
                mode_before = self.mode          # chế độ lúc nhận sự kiện (một cú bấm chỉ tác động 1 chế độ)
                if event.type == pygame.QUIT:
                    return self.quit()
                if event.type == pygame.KEYDOWN and self.key(event.key) == "quit":
                    return self.quit()
                if (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                        and self.mode in ("play", "dead", "clear")):
                    self.hud_click(event.pos)
                elif (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                        and self.mode == "shop"):
                    self.shop_click(event.pos)
                elif (self.mode == "pause" and event.type in
                        (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN)):
                    self.pause_mouse(event)
                if (self.mode == "menu" and mode_before == "menu" and event.type in
                        (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN)
                        and self.menu_mouse(event) == "quit"):
                    return self.quit()
            g = self.read_gesture()
            if self.want_quit:
                return self.quit()
            if self.mode == "play":
                if self.hitstop > 0:                 # đứng hình thoáng chốc khi chém trúng
                    self.hitstop -= dt
                else:
                    self.update(dt, pygame.key.get_pressed(), g)
            self.draw(dt)

    def quit(self):
        if self.gesture:
            self.gesture.stop()
        self.save()
        pygame.quit()

    def bring_to_front(self):
        """Windows: đưa cửa sổ game lên trên cùng (khỏi bị VS Code/terminal che mất)."""
        if os.name != "nt":
            return
        try:
            import ctypes
            hwnd = pygame.display.get_wm_info()["window"]
            user32 = ctypes.windll.user32
            user32.keybd_event(0x12, 0, 0, 0)          # nhấn Alt để Windows cho phép chuyển cửa sổ
            user32.ShowWindow(hwnd, 9)
            user32.SetForegroundWindow(hwnd)
            user32.keybd_event(0x12, 0, 2, 0)
        except Exception:
            pass
