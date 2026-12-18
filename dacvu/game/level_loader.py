"""Nạp màn chơi: map, NPC, chỗ xuất hiện."""
import sys

import pygame

from dacvu.maps import loader as tm
from dacvu.config import *
from dacvu.assets import *
from dacvu.weapon_fx import *
from dacvu.sound import *
from dacvu.maps.tiled_entities import *
from dacvu.input_keys import *
from dacvu.entities import *


class LevelLoaderMixin:
    """Nạp màn chơi: map, NPC, chỗ xuất hiện."""

    # ------------------------------------------------ nạp màn
    def open_level(self, index):
        self.all_done = False            # đang vào chơi màn: chưa tính là đã hết game
        self.sfx.stop()
        self.music_pause(False)
        self.level = index
        path = self.paths[index]
        if not path.exists():
            sys.exit(f"Không tìm thấy file map: {path.resolve()}")
        (self.images, self.solids, self.hazards,
         self.width, self.height) = tm.load_map(path)
        size = (int(min(self.width, tm.VIEW_W) * tm.SCALE),
                int(min(self.height, tm.VIEW_H) * tm.SCALE))
        try:   # cửa sổ không được cao/rộng hơn màn hình (trừ thanh tiêu đề + taskbar)
            desk_w, desk_h = pygame.display.get_desktop_sizes()[0]
            size = (min(size[0], max(400, desk_w - 40)), min(size[1], max(300, desk_h - 140)))
        except Exception:
            pass
        size = (int(size[0] // tm.SCALE * tm.SCALE), int(size[1] // tm.SCALE * tm.SCALE))
        if self.screen is None or self.screen.get_size() != size:
            self.screen = pygame.display.set_mode(size)
        pygame.display.set_caption(f"Đặc vụ bóng đêm - {path.name}")
        self.canvas = pygame.Surface((int(size[0] / tm.SCALE), int(size[1] / tm.SCALE)))

        self.enemies, self.bullets, self.coins, self.particles = [], [], [], []
        self.hint_t = HINT_TIME                      # đếm ngược hiện hướng dẫn phím
        self.item_drops, self.drop_miss = [], 0   # vật phẩm rơi trên đất, số quái hạ liên tiếp chưa rơi gì
        self.shots, self.rings = [], []       # chưởng của người chơi, vòng nổ
        self.hitfx = []          # [x, y, giây] hiệu ứng trúng đòn
        self.boss = self.npc = None
        self.build_entities(path, index)
        self.setup_spawner(index)
        self.player = Player(self.find_spawn(), self.char)
        self.player.hp = self.max_hp()
        self.apply_upgrades()
        self.player.mana = self.player.mana_max       # vào màn: MP đầy theo mức đã nâng
        self.player.armor_hp = self.player.armor_max  # vào màn: giáp đầy theo mức đã nâng
        self.player.unstick(self.solids)
        self.cam = (0, 0)
        self.clear_t = 0.0
        self.result, self.clear_anim, self.clear_stars_shown = None, 0.0, 0
        self.dialog = (0, 0)
        self.dlg_done, self.dlg_shown = False, (-1, 0)
        # hiệu ứng "cảm giác đánh"
        self.shake = 0.0          # biên độ rung màn hình (pixel của canvas)
        self.hitstop = 0.0        # giây đứng hình khi chém trúng
        self.floaters = []        # chữ bay lên: [x, y, chữ, màu, tuổi, cỡ chữ]
        self.combo, self.combo_t, self.best_combo = 0, 0.0, 0
        self.fade = 1.0           # 1 = đen kín, giảm dần về 0 khi vào màn
        self.dt = 1 / 60
        self.boss_ghost = 1.0     # vạch máu boss "trễ" để thấy lượng máu vừa mất
        self.boss_intro = False
        self.title = [f"MÀN {index + 1}", OBJECTIVES[min(index, len(OBJECTIVES) - 1)],
                      (255, 190, 90), 2.6]
        self.mode = "dialog" if self.npc else "play"

    def cut(self, layer, group):
        xs, ys = [c[0] for c in group], [c[1] for c in group]
        area = pygame.Rect(min(xs) * TILE, min(ys) * TILE,
                           (max(xs) - min(xs) + 1) * TILE,
                           (max(ys) - min(ys) + 1) * TILE)
        picture = tm.ENTITY_IMAGES[layer].subsurface(area).copy()
        bounds = picture.get_bounding_rect()
        if bounds.w == 0:
            bounds = picture.get_rect()
        sprite = picture.subsurface(bounds).copy()
        return sprite, pygame.Rect(area.x + bounds.x, area.y + bounds.y,
                                   bounds.w, bounds.h)

    def build_entities(self, path, index):
        found = read_entities(path)
        counts = {}
        for set_name, group in ([] if SPAWN_MODE else found.get("enemy", [])):
            if len(group) < 2:
                print(f"CHÚ Ý {path.name}: ô lẻ ở cột {group[0][0]}, hàng {group[0][1]} "
                      f"trong layer Enemy bị bỏ qua (có thể là một phần của boss).")
                continue
            sprite, box = self.cut("enemy", group)
            cfg = ENEMY_TYPES.get(set_name, DEFAULT_ENEMY)
            body = box.inflate(-int(box.w * 0.3), 0)
            enemy = Enemy(body, sprite, cfg, "quai_" + set_name.lower())
            enemy.unstick(self.solids)
            self.enemies.append(enemy)
            counts[set_name] = counts.get(set_name, 0) + 1
        bosses = [] if SPAWN_MODE else sorted(found.get("boss", []), key=lambda g: -len(g[1]))
        if bosses:
            sprite, box = self.cut("boss", bosses[0][1])
            cfg = BOSSES[min(index, len(BOSSES) - 1)]
            self.boss = Boss(box.inflate(-int(box.w * 0.2), 0), sprite, cfg,
                             f"boss{index + 1}")
            self.boss.scale = BOSS_SCALE
            r = self.boss.rect
            r.size = (int(r.w * BOSS_SCALE), int(r.h * BOSS_SCALE))
            r.midbottom = (box.centerx, box.bottom)
            self.boss.unstick(self.solids)
            self.enemies.append(self.boss)
        npcs = sorted(found.get("npc", []), key=lambda g: -len(g[1]))
        if npcs and NPC_FROM_LAYER:
            self.npc_sprite, self.npc = self.cut("npc", npcs[0][1])
        else:
            self.place_default_npc(index)          # map không có layer NPC: tự đặt NPC của map này
        print(f"{path.name}: "
              + ("quái spawn ngẫu nhiên, boss xuất hiện sau khi diệt đủ quái"
                 if SPAWN_MODE else ", ".join(f"{k} x{v}" for k, v in counts.items())
                 + f" | boss: {'có' if self.boss else 'KHÔNG'}")
              + f" | NPC: {'có' if self.npc else 'KHÔNG'}")

    def place_default_npc(self, index):
        """Đặt NPC (npc1/npc2/npc3 theo map) đứng trên mặt đất đầu tiên từ cột NPC_DEFAULT_X,
        không cần vẽ layer NPC trong Tiled. Nền không cần chạm đáy map."""
        frames = anim_frames(f"npc{index + 1}", "idle")
        if frames:
            bounds = frames[0].get_bounding_rect()
            w, h = max(8, bounds.w), max(16, bounds.h)
        else:
            w, h = 16, 30
        self.npc = None
        for x in range(NPC_DEFAULT_X, self.width - w, 4):
            tops = []
            for solid in self.solids:
                if solid.left < x + w and solid.right > x:
                    box = pygame.Rect(x, solid.top - h, w, h)
                    if (box.collidelist(self.solids) == -1
                            and box.inflate(6, 6).collidelist(self.hazards) == -1):
                        tops.append(solid.top)
            if tops:
                self.npc = pygame.Rect(x, max(tops) - h, w, h)   # đứng trên nền thấp nhất
                break
        if self.npc is None:       # không thấy nền nào: vẫn đặt NPC để không bị mất
            self.npc = pygame.Rect(NPC_DEFAULT_X, max(0, self.height - 3 * TILE - h), w, h)
            print(f"CHÚ Ý: không tìm được mặt đất để đặt NPC của map {index + 1}, đặt tạm")
        print(f"NPC map {index + 1} tự đặt tại x={self.npc.x}, y={self.npc.y} "
              f"(ảnh npc{index + 1}: {'có' if frames else 'THIẾU, đang dùng hình xanh tạm'})")
        self.npc_sprite = pygame.Surface((w, h), pygame.SRCALPHA)   # hình tạm nếu thiếu ảnh npc
        self.npc_sprite.fill((90, 200, 255, 255))

    def find_spawn(self):
        if self.npc:
            for offset in (34, 60, 12):
                for lift in range(0, 6):
                    box = pygame.Rect(self.npc.right + offset, self.npc.bottom - PH - lift,
                                      PW, PH)
                    if (box.collidelist(self.solids) == -1
                            and box.move(0, 3).collidelist(self.solids) != -1):
                        return box
        for x in range(8, self.width - PW, 8):
            ground = self.height
            for solid in sorted(self.solids, key=lambda r: -r.bottom):
                if solid.left < x + PW and solid.right > x and solid.bottom >= ground:
                    ground = min(ground, solid.top)
            box = pygame.Rect(x, ground - PH, PW, PH)
            if ground < self.height and box.collidelist(self.solids) == -1:
                return box
        return pygame.Rect(24, 0, PW, PH)
