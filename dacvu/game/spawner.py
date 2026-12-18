"""3 đợt quái, quái tinh anh và gọi boss."""
import random

import pygame

from dacvu.config import *
from dacvu.assets import *
from dacvu.weapon_fx import *
from dacvu.sound import *
from dacvu.maps.tiled_entities import *
from dacvu.input_keys import *
from dacvu.entities import *


class SpawnerMixin:
    """3 đợt quái, quái tinh anh và gọi boss."""

    def spawn_minions(self, boss, count):
        for k in range(count):
            side = -1 if k % 2 == 0 else 1
            x = boss.rect.centerx + side * (110 + 55 * (k // 2))
            x = max(20, min(self.width - 20, x))
            minion = Enemy(pygame.Rect(x - 8, boss.rect.bottom - 30, 16, 30),
                           None, MINION, "quai_minion")
            minion.unstick(self.solids)
            self.enemies.append(minion)
            self.sparks(x, boss.rect.bottom - 10, (140, 200, 255))

    # ------------------------------------------------ quái spawn ngẫu nhiên + gọi boss
    def setup_spawner(self, index):
        """Đặt lại bộ đếm mỗi lần vào màn (cả khi chơi lại)."""
        self.spawn_mode = SPAWN_MODE
        self.kills = 0
        self.kills_needed = WAVE1_KILLS[min(index, len(WAVE1_KILLS) - 1)]
        self.wave, self.wave_state = 1, "fight"      # đợt hiện tại (1..3), "fight" | "break"
        self.wave_t = 0.0                            # đếm giờ: nghỉ giữa đợt / trụ vững
        self.wave_kills = 0
        self.cluster_t = 1.5
        self.elite, self.elite_fill_t = None, 0.0
        self.boss_called = False
        self.warn_t = None                          # None: chưa cảnh báo | số giây còn lại của cảnh báo
        self.spawn_t = 1.2                          # con đầu tiên hiện sau khoảng 1 giây
        if not SPAWN_MODE:
            return
        for name in MAP_MONSTERS[min(index, len(MAP_MONSTERS) - 1)]:
            self.preload(MONSTERS[name])            # nạp sẵn ảnh, khỏi giật lúc quái hiện
        boss = BOSSES[min(index, len(BOSSES) - 1)]
        self.preload(boss)
        for name in boss.get("summon_types", ()):
            self.preload(MONSTERS[name])

    def preload(self, cfg):
        art, names = cfg["art"], []
        for value in cfg["anims"].values():
            names += list(value) if isinstance(value, (list, tuple)) else [value]
        specs = list(cfg.get("attacks", {}).values())
        for spec in specs:
            anim = spec.get("anim")
            names += [anim] if isinstance(anim, str) else [n for _, n in anim or ()]
            names += [spec[k] for k in ("charge_fx", "beam_fx") if k in spec]
        for name in names:
            if name:
                anim_frames(art, name)
        for src in [cfg] + specs:
            if src.get("bullet_art"):
                anim_frames(*src["bullet_art"][:2])

    def find_spot(self, cfg, lo, hi, side=None):
        """Chọn chỗ trống ngẫu nhiên cách người chơi lo..hi pixel (trái hoặc phải).
        Quái đi bộ đứng trên nền gần tầm người chơi; quái bay lơ lửng phía trên.
        Trả về Rect hoặc None nếu không tìm được."""
        p = self.player
        w, h = art_box(cfg, 0, 0).size
        flying = cfg.get("kind", "melee").startswith("fly")
        for attempt in range(80):
            cx = int(p.rect.centerx + (side or random.choice((-1, 1))) * random.uniform(lo, hi))
            if not w // 2 + 4 <= cx <= self.width - w // 2 - 4:
                continue
            if flying:
                if "hover" in cfg:
                    cy = p.rect.centery + cfg["hover"] - random.randint(0, 15)
                else:
                    cy = p.rect.centery - random.randint(20, 80)
                box = pygame.Rect(cx - w // 2, cy - h // 2, w, h)
                if box.top > 4 and box.collidelist(self.solids) == -1:
                    return box
                continue
            tops = list({s.top for s in self.solids if s.left <= cx < s.right})
            random.shuffle(tops)
            for top in tops:
                if attempt < 60 and abs(top - p.rect.bottom) > 40:
                    continue                         # ưu tiên nền cùng tầm người chơi (đuổi được)
                box = pygame.Rect(cx - w // 2, top - h, w, h)
                feet = (pygame.Rect(box.left, top, 3, 3), pygame.Rect(box.right - 3, top, 3, 3))
                if (box.collidelist(self.solids) == -1
                        and box.collidelist(self.hazards) == -1
                        and all(f.collidelist(self.solids) != -1 for f in feet)):
                    return box
        return None

    def add_monster(self, name, box, summoned=False):
        cfg = MONSTERS[name]
        monster = Monster(box, cfg, summoned)
        monster.facing = 1 if self.player.rect.centerx > box.centerx else -1
        self.enemies.append(monster)
        self.sparks(box.centerx, box.centery, cfg["color"])
        return monster

    # ---- hệ thống đợt
    def wave_monsters(self):
        return [e for e in self.enemies if isinstance(e, Monster) and not e.dead and not e.is_boss]

    def spawn_pick(self, air_bonus=1.0, melee_only=False):
        names = MAP_MONSTERS[min(self.level, len(MAP_MONSTERS) - 1)]
        if melee_only:
            names = [n for n in names if MONSTERS[n]["kind"] == "melee"] or names
        weights = []
        for n in names:
            k = MONSTERS[n]["kind"]
            weights.append(MONSTERS[n]["weight"] * (air_bonus if (k.startswith("fly") or k == "ranged") else 1.0))
        return random.choices(names, weights=weights)[0]

    def spawn_monster(self, air_bonus=1.0, side=None):
        name = self.spawn_pick(air_bonus)
        box = self.find_spot(MONSTERS[name], *SPAWN_DIST, side=side)
        if box is not None:
            self.add_monster(name, box)
            return True
        return False

    def spawn_cluster(self):
        """Đợt 2: 4-5 con cùng lúc, chia ra hai phía."""
        n = random.randint(*WAVE2_CLUSTER_SIZE)
        first = random.choice((-1, 1))
        cap = WAVE2_MAX_ALIVE[min(self.level, len(WAVE2_MAX_ALIVE) - 1)] + 2
        for k in range(n):
            if len(self.wave_monsters()) >= cap:
                break
            self.spawn_monster(WAVE2_AIR_BONUS, side=first if k % 2 == 0 else -first)
        self.add_shake(3)

    def spawn_elite(self):
        lv = min(self.level, len(ELITE_HP) - 1)
        name = self.spawn_pick(melee_only=True)
        cfg = dict(MONSTERS[name])
        cfg.update(name="Tinh anh " + cfg["name"], hp=ELITE_HP[lv], dmg=int(cfg["dmg"] * ELITE_DMG_MULT),
                   scale=cfg.get("scale", 1.0) * ELITE_SCALE_MULT, gold=ELITE_GOLD[lv],
                   reach=int(cfg.get("reach", 18) * ELITE_SCALE_MULT))
        box = self.find_spot(cfg, 150, 280) or self.find_spot(cfg, 90, 340)
        if box is None:
            p = self.player
            box = art_box(cfg, p.rect.centerx + 150, p.rect.bottom)
        elite = Monster(box, cfg, elite=True)
        elite.unstick(self.solids)
        elite.facing = 1 if self.player.rect.centerx > box.centerx else -1
        self.enemies.append(elite)
        self.elite = elite
        self.add_shake(8)
        for _ in range(16):
            self.sparks(box.centerx, box.centery, (255, 150, 90))

    def wipe_monsters(self):
        """Hết đợt: quái còn lại tan biến (không rơi vàng, không tính điểm)."""
        for e in self.wave_monsters():
            e.hp = -9999
            e.dead_t = 0.0
            self.sparks(e.rect.centerx, e.rect.centery, (190, 130, 255))
        self.bullets.clear()

    def end_wave(self):
        self.wipe_monsters()
        if self.wave >= 3:
            self.start_boss_warning()
            return
        self.wave_state, self.wave_t = "break", WAVE_BREAK
        self.title = [f"ĐỢT {self.wave} HOÀN THÀNH", "", (140, 255, 160), 2.6]
        self.sfx.play("buy", min_gap=0.0)

    def begin_wave(self, number):
        self.wave, self.wave_state, self.wave_kills = number, "fight", 0
        self.spawn_t = 1.0
        lv = min(self.level, len(WAVE2_TIME) - 1)
        if number == 2:
            self.wave_t = WAVE2_TIME[lv]
            self.cluster_t = 1.5
            sub = ""                                 # nhiệm vụ đã hiện ở bảng góc màn hình
        else:
            self.elite, self.elite_fill_t = None, ELITE_REFILL
            self.cluster_t = 1.2                     # dùng làm đếm giờ gọi tinh anh
            sub = ""
        self.title = [f"ĐỢT {number}", sub, (255, 220, 120), 2.6]
        self.sfx.play("click", min_gap=0.0)
        self.add_shake(5)

    def start_boss_warning(self):
        self.warn_t = BOSS_WARNING
        self.sfx.play("warning", min_gap=0.0)
        self.title = ["CẢNH BÁO!", "Có thứ gì đó rất nguy hiểm đang tới...", (255, 90, 90), 2.6]
        self.add_shake(7)

    def wave_hud(self):
        """(tên đợt, nhiệm vụ, tiến độ) hiện góc trên màn hình."""
        if self.boss_called or self.warn_t is not None:
            return None
        if self.wave_state == "break":
            return (f"ĐỢT {self.wave} HOÀN THÀNH", f"Chuẩn bị đợt {self.wave + 1}", "")
        if self.wave == 1:
            return ("ĐỢT 1/3", f"Nhiệm vụ: Diệt {self.kills_needed} quái",
                    f"Diệt quái: {min(self.wave_kills, self.kills_needed)}/{self.kills_needed}")
        if self.wave == 2:
            total = WAVE2_TIME[min(self.level, len(WAVE2_TIME) - 1)]
            return ("ĐỢT 2/3", f"Nhiệm vụ: Trụ vững {int(total)} giây",
                    f"Còn lại: {max(0, int(self.wave_t + 0.99))} giây")
        alive = self.elite is not None and not self.elite.dead
        return ("ĐỢT 3/3", "Nhiệm vụ: Hạ quái tinh anh",
                "Quái tinh anh: còn sống" if alive else "Quái tinh anh: sắp xuất hiện")

    def update_spawner(self, dt):
        if not self.spawn_mode or self.boss_called:
            return
        if self.warn_t is not None:
            self.warn_t -= dt
            if self.warn_t <= 0:
                self.warn_t = None
                self.call_boss()                     # boss ra, quái còn lại chết hết
            return
        lv = min(self.level, len(MAX_ALIVE) - 1)
        if self.wave_state == "break":
            self.wave_t -= dt
            if self.wave_t <= 0:
                self.begin_wave(self.wave + 1)
            return
        alive = len(self.wave_monsters())
        if self.wave == 1:
            if self.wave_kills >= self.kills_needed:
                return self.end_wave()
            every, cap, air = SPAWN_EVERY, MAX_ALIVE[lv], 1.0
        elif self.wave == 2:
            self.wave_t -= dt
            if self.wave_t <= 0:
                return self.end_wave()
            self.cluster_t -= dt
            if self.cluster_t <= 0:
                self.cluster_t = random.uniform(*WAVE2_CLUSTER)
                self.spawn_cluster()
            every, cap, air = WAVE2_SPAWN_EVERY, WAVE2_MAX_ALIVE[min(self.level, len(WAVE2_MAX_ALIVE) - 1)], WAVE2_AIR_BONUS
        else:
            if self.elite is None:
                self.cluster_t -= dt
                if self.cluster_t <= 0:
                    self.spawn_elite()
                    for k in range(ELITE_ESCORTS[min(self.level, len(ELITE_ESCORTS) - 1)]):
                        self.spawn_monster(side=-1 if k % 2 == 0 else 1)
                return
            if self.elite.dead:
                return self.end_wave()
            if self.elite not in self.enemies:       # tinh anh rơi khỏi map: gọi lại
                self.elite = None
                self.cluster_t = 0.5
                return
            self.elite_fill_t -= dt                  # quân nhỏ ít quá thì bổ sung dần
            if alive < 3 and self.elite_fill_t <= 0:
                self.elite_fill_t = ELITE_REFILL
                self.spawn_monster()
            return
        self.spawn_t -= dt
        if alive == 0:
            self.spawn_t = min(self.spawn_t, 0.5)    # hết quái thì không bắt người chơi chờ lâu
        if self.spawn_t > 0:
            return
        self.spawn_t = random.uniform(*every)
        if alive >= cap:
            return                                   # đủ quái trên màn hình rồi, chờ con khác chết
        self.spawn_monster(air)

    def call_boss(self):
        """Đủ số quái: quái còn lại chết hết, boss xuất hiện."""
        self.boss_called = True
        p = self.player
        for e in self.enemies:
            if not e.dead:
                e.hp = -9999                         # chết ngay, không rơi vàng, không tính điểm
                e.dead_t = 0.0
                self.sparks(e.rect.centerx, e.rect.centery, (190, 130, 255))
        self.bullets.clear()
        cfg = BOSSES[min(self.level, len(BOSSES) - 1)]
        box = self.find_spot(cfg, *BOSS_DIST) or self.find_spot(cfg, 90, 340)
        if box is None:                              # map quá chật: đặt cạnh người chơi
            side = 1 if p.rect.centerx < self.width / 2 else -1
            box = art_box(cfg, p.rect.centerx + side * 150, p.rect.bottom)
        boss = BossMonster(box, cfg)
        boss.unstick(self.solids)
        boss.facing = 1 if p.rect.centerx > boss.rect.centerx else -1
        self.boss = boss
        self.enemies.append(boss)
        self.boss_ghost, self.boss_intro = 1.0, True
        self.title = ["BOSS XUẤT HIỆN!", cfg["name"], (255, 90, 90), 2.6]
        self.add_shake(10)
        for _ in range(24):
            self.sparks(boss.rect.centerx, boss.rect.centery, (190, 130, 255))

    def spawn_summons(self, boss):
        """Boss gọi quân tiếp viện (số lượng theo lần gọi)."""
        cfg = boss.cfg
        counts = cfg.get("summon_count", (2, 3, 4))
        count = counts[max(0, min(boss.summoned, len(counts)) - 1)]
        for k in range(count):
            name = random.choice(cfg["summon_types"])
            mcfg = MONSTERS[name]
            side = -1 if k % 2 == 0 else 1
            x = max(20, min(self.width - 20, boss.rect.centerx + side * (90 + 50 * (k // 2))))
            fly = mcfg["kind"].startswith("fly")
            box = art_box(mcfg, x, boss.rect.bottom - (50 if fly else 0))
            monster = self.add_monster(name, box, summoned=True)
            monster.unstick(self.solids)
