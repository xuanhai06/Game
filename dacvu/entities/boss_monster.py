"""Boss dùng ảnh theo map, bộ chiêu khai báo trong BOSSES."""
import math
import random

import pygame

from dacvu.config import *
from dacvu.assets import *
from dacvu.entities.actor import *
from dacvu.entities.enemy import *


class BossMonster(Boss):
    """Boss dùng ảnh map*_boss_*. Bộ chiêu khai báo trong BOSSES[...]["attacks"]."""

    def __init__(self, box, cfg):
        super().__init__(box, None, cfg, cfg["art"])
        self.scale = cfg.get("scale", 1.0)
        self.art_left = cfg.get("faces_left", False)
        self.anims = cfg["anims"]
        self.anchor_anim = self.anims["idle"]
        self.attacks = cfg["attacks"]
        self.intro_t = BOSS_INTRO                       # đang hiện hình: chưa đánh được
        self.age = 0.0
        self.alert = True
        self.atk = None                                 # tên chiêu đang dùng
        self.atk_t = 0.0
        self.fired = False
        self.sfx_pending = None                         # (khóa âm, tiến độ chiêu) đang chờ phát
        self.cool = {}
        self.state, self.timer = "idle", 0.6
        frames = len(anim_frames(self.key, self.anims["death"]) or ())
        self.death_time = max(0.9, frames / 12)
        self.fade_start = self.death_time + 0.8

    def take_hit(self, dmg, direction):
        if self.intro_t > 0:
            return False
        return super().take_hit(dmg, direction)

    @property
    def telegraph(self):
        if self.atk is None:
            return False
        spec = self.attacks[self.atk]
        return (spec["kind"] != "summon"
                and self.atk_t / spec["dur"] < spec.get("window", (0.5, 0.8))[0])

    # ---- hình vẽ
    def pose(self):
        a = self.anims
        if self.intro_t > 0:
            return a["idle"], None
        if self.state in ("attack", "summon") and self.atk:
            spec = self.attacks[self.atk]
            f = min(1.0, self.atk_t / spec["dur"])
            if spec["kind"] == "dash":                  # lao: chạy vòng lặp sau khi gồng
                return (a["walk"] if f >= spec["window"][0] else a["idle"]), None
            anim = spec["anim"]
            if isinstance(anim, str):
                return anim, f
            start = 0.0                                  # chiêu nhiều giai đoạn (charge rồi glow)
            for end, name in anim:
                if f <= end:
                    return name, (f - start) / (end - start)
                start = end
            return anim[-1][1], 1.0
        if self.state == "walk":
            return a["walk"], None
        if self.flash > 0 and a.get("hurt") and self.state in ("idle", "recover"):
            return a["hurt"], 1.0 - min(1.0, self.flash / 0.12)
        return a["idle"], None

    def death_pose(self):
        return self.anims["death"], min(1.0, self.dead_t / self.death_time)

    def beam_origin(self, spec):
        """Điểm bắn tia laser trong thế giới (beam_y: độ cao so với chân boss, beam_dx: lệch trước mặt)."""
        return (self.rect.centerx + self.facing * spec.get("beam_dx", self.rect.w // 2),
                self.rect.bottom - spec.get("beam_y", 16), spec.get("beam_scale", 1.0))

    def beam_len(self, spec):
        frames = anim_frames(self.key, spec["beam_fx"])
        width = frames[0].get_width() if frames else 300
        return int((width - spec["origin"][0]) * spec.get("beam_scale", 1.0))

    def beam_angle(self, spec):
        """Góc chúc xuống của tia (radian): chạm mặt đất đúng ở cuối tia."""
        if not spec.get("beam_tilt"):
            return 0.0
        wy = self.beam_origin(spec)[1]
        drop = max(0, (self.rect.bottom - 2) - wy)
        return math.asin(min(0.6, drop / max(self.beam_len(spec), 1)))

    def beam_rect(self, spec):
        wx, wy, s = self.beam_origin(spec)
        length = self.beam_len(spec)
        height = spec.get("beam_h", 12)
        return pygame.Rect(wx if self.facing > 0 else wx - length, int(wy - height / 2),
                           length, height)

    def beam_zone(self, spec, prect):
        """Trả về prect nếu tia (đường chếch từ đầu boss) chạm người chơi, ngược lại None."""
        wx, wy, s = self.beam_origin(spec)
        ang, length = self.beam_angle(spec), self.beam_len(spec)
        reach = prect.inflate(0, spec.get("beam_h", 12))
        for t in range(0, length, 4):
            x = wx + self.facing * math.cos(ang) * t
            y = wy + math.sin(ang) * t
            if reach.collidepoint(x, y):
                return prect
        return None

    def draw_fx(self, canvas, cam):
        if self.dead or self.atk is None:
            return
        spec = self.attacks[self.atk]
        if spec["kind"] != "laser":
            return
        f = self.atk_t / spec["dur"]
        lo, hi = spec["window"]
        if f < lo:
            frames, progress = anim_frames(self.key, spec["charge_fx"]), f / lo
        elif f <= hi:
            frames, progress = anim_frames(self.key, spec["beam_fx"]), (f - lo) / (hi - lo)
        else:
            return
        if not frames:                                   # thiếu ảnh: vẽ vạch màu thay tia
            if lo <= f <= hi:
                pygame.draw.rect(canvas, (120, 230, 255),
                                 self.beam_rect(spec).move(-cam[0], -cam[1]))
            return
        wx, wy, s = self.beam_origin(spec)
        ox, oy = spec["origin"]
        image = scaled(frames[min(int(progress * len(frames)), len(frames) - 1)], s)
        px, py = ox * s, oy * s                          # điểm gốc của tia trong ảnh
        if self.facing < 0:
            image = pygame.transform.flip(image, True, False)
            px = image.get_width() - px
        ang = self.beam_angle(spec)
        if ang:                                          # xoay quanh điểm gốc (mắt boss)
            r = int(math.hypot(image.get_width(), image.get_height())) + 2
            big = pygame.Surface((2 * r, 2 * r), pygame.SRCALPHA)
            big.blit(image, (round(r - px), round(r - py)))
            deg = math.degrees(ang)
            big = pygame.transform.rotate(big, -deg if self.facing > 0 else deg)
            canvas.blit(big, (round(wx - big.get_width() / 2 - cam[0]),
                              round(wy - big.get_height() / 2 - cam[1])))
        else:
            canvas.blit(image, (round(wx - px - cam[0]), round(wy - py - cam[1])))

    # ---- chiêu thức
    def begin(self, name, dx):
        spec = self.attacks[name]
        self.atk, self.atk_t, self.fired, self.hit_done = name, 0.0, False, False
        self.state = "summon" if spec["kind"] == "summon" else "attack"
        self.facing = 1 if dx > 0 else -1
        self.cool[name] = spec.get("cooldown", 0.0)
        self.sfx_pending = BOSS_SFX.get(self.cfg["art"], {}).get(name)

    def choose(self, gap, dx):
        options = []
        for name, spec in self.attacks.items():
            lo, hi = spec["gap"]
            if spec["kind"] != "summon" and lo <= gap <= hi and self.cool.get(name, 0.0) <= 0:
                options += [name] * spec.get("weight", 1)
        far = gap > self.cfg.get("approach_gap", 140)
        if options and not (far and random.random() < self.cfg.get("approach", 0.45)):
            self.begin(random.choice(options), dx)
        else:                                            # xa quá / chưa chiêu nào dùng được: tiến lại gần
            self.state, self.timer = "walk", random.uniform(0.7, 1.3)

    def shoot(self, game, spec):
        count = spec.get("count", 1)
        for k in range(count):
            spread = (k - (count - 1) / 2) * 35
            game.bullets.append(Bullet(
                self.rect.centerx + self.facing * (self.rect.w // 2 + 4),
                self.rect.bottom - spec.get("muzzle_y", 18), self.facing * spec["speed"],
                spread, spec.get("dmg", self.cfg["dmg"]), (120, 220, 255),
                spec.get("bullet_size", 4), life=2.4, art=spec.get("bullet_art")))

    def run_attack(self, game, dt, p):
        spec = self.attacks[self.atk]
        kind = spec["kind"]
        self.atk_t += dt
        f = self.atk_t / spec["dur"]
        lo, hi = spec.get("window", (0.5, 0.8))
        if self.sfx_pending and f >= self.sfx_pending[1]:
            game.sfx.play(self.sfx_pending[0], min_gap=0.0)
            self.sfx_pending = None
        vx, zone = 0.0, None
        if kind == "melee":
            zone = self.front_rect(spec["reach"])
        elif kind == "area":
            height = spec.get("height", 30)
            zone = pygame.Rect(self.rect.centerx - spec["radius"], self.rect.bottom - height,
                               spec["radius"] * 2, height)
        elif kind == "laser":
            zone = self.beam_zone(spec, p.rect)
        elif kind == "dash":
            if lo <= f <= hi:
                vx, zone = self.facing * spec["speed"], self.rect
        elif kind == "shoot" and f >= spec["fire"] and not self.fired:
            self.fired = True
            self.shoot(game, spec)
        elif kind == "summon" and f >= spec["fire"] and not self.fired:
            self.fired = True
            game.spawn_summons(self)
        if (zone is not None and lo <= f <= hi and (kind == "laser" or not self.hit_done)
                and (zone.colliderect(p.rect)
                     or (kind == "melee" and self.rect.colliderect(p.rect)))):
            self.hit_done = True
            if p.hurt(spec.get("dmg", self.cfg["dmg"]), self.rect.centerx):
                game.sparks(p.rect.centerx, p.rect.centery, (255, 80, 80))
        if self.atk_t >= spec["dur"]:
            self.finish_attack(spec)
        return vx

    def finish_attack(self, spec=None):
        spec = spec or self.attacks[self.atk]
        self.state, self.timer = "recover", spec.get("recover", 0.7)
        self.atk = None

    def update(self, game, dt):
        self.age += dt
        if self.dead:
            self.dead_t += dt
            self.step(0, dt, game.solids, game.width)
            return
        p, cfg = game.player, self.cfg
        dx = p.rect.centerx - self.rect.centerx
        gap = abs(dx) - (self.rect.w + p.rect.w) / 2
        for name in self.cool:
            self.cool[name] = max(0.0, self.cool[name] - dt)
        if self.intro_t > 0:                             # hiện hình: tia sáng + rung màn hình
            self.intro_t -= dt
            self.facing = 1 if dx > 0 else -1
            if random.random() < 0.5:
                game.sparks(self.rect.centerx + random.randint(-20, 20),
                            self.rect.bottom - random.randint(0, 40), (190, 130, 255))
            game.add_shake(2.0)
            self.step(0, dt, game.solids, game.width)
            return
        marks = cfg.get("summon_at", SUMMON_AT)
        if (cfg.get("summon") and "summon" in self.attacks and self.summoned < len(marks)
                and self.state not in ("attack", "summon")
                and self.hp <= self.max_hp * marks[self.summoned]):
            self.summoned += 1
            self.begin("summon", dx)
        vx = 0.0
        self.timer -= dt
        if self.state == "idle":
            self.facing = 1 if dx > 0 else -1
            if self.timer <= 0:
                if p.hp > 0:
                    self.choose(gap, dx)
                else:
                    self.timer = 0.5
        elif self.state == "walk":
            self.facing = 1 if dx > 0 else -1
            stop = cfg.get("stop_gap", 14)
            if gap > stop and self.ledge_ahead(game.solids):
                vx = self.facing * cfg["speed"]
            if self.timer <= 0 or gap <= stop:
                self.state, self.timer = "idle", 0.15
        elif self.state in ("attack", "summon"):
            vx = self.run_attack(game, dt, p)
        elif self.state == "recover" and self.timer <= 0:
            self.state, self.timer = "idle", 0.35
        self.vx_now = vx
        wall = self.step(vx, dt, game.solids, game.width)
        if wall and self.state == "attack" and self.atk \
                and self.attacks[self.atk]["kind"] == "dash":
            self.finish_attack()                         # đâm vào tường: dừng cú lao
