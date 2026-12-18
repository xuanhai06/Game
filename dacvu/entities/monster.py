"""Quái spawn ngẫu nhiên dùng ảnh theo map (bảng MONSTERS)."""
import math
import random

import pygame

from dacvu.config import *
from dacvu.assets import *
from dacvu.entities.actor import *
from dacvu.entities.enemy import *


# ---------------------------------------------------------------- QUÁI + BOSS DÙNG ẢNH THEO MAP
def art_box(cfg, cx, bottom):
    """Hộp va chạm (Rect) đặt giữa cx, chân tại bottom; kích thước tính từ ảnh đứng yên."""
    w, h = art_body(cfg["art"], cfg["anims"]["idle"], cfg.get("scale", 1.0),
                    cfg.get("body_w", 0.65), (16, 30))
    return pygame.Rect(int(cx - w // 2), int(bottom - h), w, h)


class Monster(Enemy):
    """Quái spawn ngẫu nhiên. Dùng bộ ảnh <art>_<động tác>_<số>.png (xem bảng MONSTERS)."""

    def __init__(self, box, cfg, summoned=False, elite=False):
        super().__init__(box, None, cfg, cfg["art"])
        self.is_elite = elite
        self.tint = ELITE_TINT if elite else None
        self.scale = cfg.get("scale", 1.0)
        self.art_left = cfg.get("faces_left", False)
        self.anims = cfg["anims"]
        self.anchor_anim = self.anims["idle"]
        self.kind = cfg["kind"]
        self.flying = self.kind.startswith("fly")
        self.is_summon = summoned
        self.age = 0.0
        self.appear = cfg.get("appear_time", 0.0)
        self.atk_t = 0.0
        self.attack_anim = self.anims["idle"]
        self.lunge = (0.0, 0.0)
        self.hunting = False
        self.bob = random.uniform(0, 6.28)
        self.t = random.uniform(0, 3)                  # mỗi con lệch nhịp hoạt ảnh
        self.cooldown = random.uniform(0.4, 1.2)
        frames = len(anim_frames(self.key, self.anims["death"]) or ())
        self.death_time = max(0.45, min(1.2, frames / FPS_ANIM)) if frames else 0.6
        self.fade_start = self.death_time + 0.3

    # ---- hình vẽ
    def pose(self):
        a = self.anims
        if self.age < self.appear and a.get("appear"):
            return a["appear"], self.age / self.appear
        if self.flash > 0 and a.get("hurt"):
            return a["hurt"], 1.0 - min(1.0, self.flash / 0.15)
        if self.state in ("windup", "strike"):
            total = self.cfg.get("windup", 0.4) + self.cfg.get("strike", 0.15)
            return self.attack_anim, min(1.0, self.atk_t / total)
        if not self.flying and abs(self.vx_now) > 1:
            return a["walk"], None
        return a["idle"], None

    def death_pose(self):
        return self.anims["death"], min(1.0, self.dead_t / self.death_time)

    # ---- chuyển động
    def fly_step(self, vx, vy, dt, solids, width):
        """Bay: không có trọng lực; self.vy chỉ là lực hất lên/xuống khi bị đánh, tắt dần."""
        self.t += dt
        self.flash = max(0.0, self.flash - dt)
        decay = max(0.0, 1 - 6 * dt)
        self.kvx *= decay
        self.vy *= decay
        wall = self._axis((vx + self.kvx) * dt, 0, solids)
        self._axis(0, (vy + self.vy) * dt, solids)
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > width:
            self.rect.right = width
        if self.rect.top < 0:
            self.rect.top = 0
        self.fx, self.fy = float(self.rect.x), float(self.rect.y)
        self.on_ground = False
        return wall

    def drift(self):
        """Bay lang thang quanh chỗ cũ khi chưa thấy người chơi."""
        if abs(self.rect.centerx - self.home_x) > 90 and \
                (self.rect.centerx - self.home_x) * self.facing > 0:
            self.facing = -self.facing
        return (self.facing * self.cfg["speed"] * 0.3,
                math.sin(self.t * 2 + self.bob) * 15)

    # ---- đòn đánh
    def start_attack(self):
        self.state, self.timer = "windup", self.cfg.get("windup", 0.4)
        self.atk_t, self.struck = 0.0, False
        choice = self.anims["attack"]
        self.attack_anim = random.choice(choice) if isinstance(choice, (list, tuple)) else choice

    def begin_strike(self, game):
        cfg, p = self.cfg, game.player
        self.state, self.timer, self.struck = "strike", cfg.get("strike", 0.15), False
        game.sfx.play("enemy_shoot" if self.kind in ("ranged", "fly_ranged") else "enemy_attack")
        if self.kind in ("ranged", "fly_ranged"):
            self.fire(game)
        elif self.kind == "fly_melee":                  # lao thẳng về phía người chơi
            dx, dy = p.rect.centerx - self.rect.centerx, p.rect.centery - self.rect.centery
            dist = math.hypot(dx, dy) or 1.0
            speed = cfg["speed"] * 3.0
            self.lunge = (dx / dist * speed, dy / dist * speed)

    def fire(self, game):
        cfg, p = self.cfg, game.player
        ox = self.rect.centerx + self.facing * 8
        speed = cfg.get("shot_speed", 140)
        if self.flying:                                 # bay: ngắm thẳng vào người chơi
            oy = self.rect.centery
            dx, dy = p.rect.centerx - ox, p.rect.centery - oy
            dist = math.hypot(dx, dy) or 1.0
            vx, vy = dx / dist * speed, dy / dist * speed
        else:                                           # đi bộ: bắn ngang tầm thân người chơi
            oy = self.rect.bottom - 16
            vx, vy = self.facing * speed, 0.0
        game.bullets.append(Bullet(
            ox, oy, vx, vy, cfg["dmg"], cfg.get("bullet_color", (255, 170, 40)),
            cfg.get("bullet_size", 3), life=(cfg.get("range", 150) + 120) / speed,
            art=cfg.get("bullet_art")))

    def strike_hit(self, game):
        p = game.player
        if self.struck or self.kind in ("ranged", "fly_ranged"):
            return
        zone = self.rect.inflate(8, 8) if self.flying else self.front_rect(
            self.cfg.get("reach", 14) + 6)
        if zone.colliderect(p.rect) or self.rect.colliderect(p.rect):
            self.struck = True
            if p.hurt(self.cfg["dmg"], self.rect.centerx):
                game.sparks(p.rect.centerx, p.rect.centery, (255, 80, 80))

    # ---- suy nghĩ: đuổi, giữ khoảng cách, quyết định đánh
    def think(self, game, dt, dx, dy, gap):
        cfg, p = self.cfg, game.player
        alive = p.hp > 0
        speed, sight = cfg["speed"], cfg.get("sight", 300)
        face = 1 if dx > 0 else -1
        vx = vy = 0.0
        if self.kind in ("melee", "ranged"):
            self.hunting = alive and gap < sight and abs(dy) < cfg.get("sight_y", 90)
            if not self.hunting:
                return self.patrol_move(game.solids, dt), 0.0
            self.facing = face
            stop = cfg["reach"] if self.kind == "melee" else cfg["range"]
            if gap <= stop:
                if self.cooldown <= 0:
                    self.start_attack()
            elif self.ledge_ahead(game.solids):
                vx = face * speed
        elif self.kind == "fly_melee":
            self.hunting = alive and abs(dx) < sight and abs(dy) < cfg.get("sight_y", 260)
            if not self.hunting:
                return self.drift()
            self.facing = face
            if math.hypot(dx, dy) <= cfg["reach"] and self.cooldown <= 0:
                self.start_attack()
            else:                                       # lượn tới sát đầu người chơi
                tx, ty = p.rect.centerx, p.rect.top + 2
                vx = max(-speed, min(speed, (tx - self.rect.centerx) * 3))
                vy = (max(-speed, min(speed, (ty - self.rect.centery) * 3))
                      + math.sin(self.t * 5 + self.bob) * 18)
        else:                                           # fly_ranged: lơ lửng, giữ khoảng cách
            keep = cfg["range"]
            self.hunting = alive and abs(dx) < sight and abs(dy) < 300
            if not self.hunting:
                return self.drift()
            self.facing = face
            if abs(dx) > keep:
                vx = face * speed
            elif abs(dx) < keep * 0.55:
                vx = -face * speed * 0.7
            ty = p.rect.centery + cfg.get("hover", -36)   # hover=0: bay ngang tầm người chơi
            vmax = speed * cfg.get("vy_mult", 0.8)
            vy = (max(-vmax, min(vmax, (ty - self.rect.centery) * 2))
                  + math.sin(self.t * 4 + self.bob) * 14)
            if abs(dx) <= keep * 1.2 and self.cooldown <= 0:
                self.start_attack()
        return vx, vy

    def update(self, game, dt):
        self.age += dt
        if self.dead:
            self.dead_t += dt
            self.step(0, dt, game.solids, game.width)
            return
        if self.age < self.appear:                       # đang hiện hình: đứng yên
            if self.flying:
                self.fly_step(0, 0, dt, game.solids, game.width)
            else:
                self.step(0, dt, game.solids, game.width)
            return
        p, cfg = game.player, self.cfg
        dx = p.rect.centerx - self.rect.centerx
        dy = p.rect.centery - self.rect.centery
        gap = abs(dx) - (self.rect.w + p.rect.w) / 2
        self.cooldown -= dt
        vx = vy = 0.0
        if self.state == "windup":
            self.atk_t += dt
            self.timer -= dt
            if self.timer <= 0:
                self.begin_strike(game)
        elif self.state == "strike":
            self.atk_t += dt
            self.timer -= dt
            if self.kind == "fly_melee":
                vx, vy = self.lunge
            self.strike_hit(game)
            if self.timer <= 0:
                self.state, self.timer = "recover", cfg.get("recover", 0.7)
                self.cooldown = cfg.get("rest", 0.6)
        elif self.state == "recover":
            self.timer -= dt
            if self.flying:
                vy = -cfg.get("recover_rise", 30.0)      # bay lùi lên một chút sau đòn
            if self.timer <= 0:
                self.state = "patrol"
        else:
            vx, vy = self.think(game, dt, dx, dy, gap)
        self.vx_now = vx
        if self.flying:
            wall = self.fly_step(vx, vy, dt, game.solids, game.width)
            if wall and self.state == "patrol" and not self.hunting:   # đang đuổi người chơi thì không quay lưng
                self.facing = -self.facing
        else:
            wall = self.step(vx, dt, game.solids, game.width)
            if wall and self.state == "patrol":
                if self.hunting and self.on_ground:
                    self.vy = -200.0                     # vướng bậc thềm: nhảy qua
                else:
                    self.facing = -self.facing
                    self.pause = 0.3
