"""Quái cũ theo layer Tiled (Enemy) và Boss cũ."""
import random

import pygame

from dacvu.config import *
from dacvu.assets import *
from dacvu.entities.actor import *
from dacvu.entities.projectiles import *


# ---------------------------------------------------------------- QUÁI
class Enemy(Actor):
    def __init__(self, box, sprite, cfg, key):
        super().__init__(box)
        self.sprite, self.cfg, self.key = sprite, cfg, key
        self.max_hp = self.hp = cfg["hp"]
        self.state, self.timer = "patrol", 0.0
        self.cooldown = random.uniform(0.5, 1.5)
        self.struck = False
        self.dead_t = 0.0
        self.facing = random.choice((-1, 1))
        self.home_x = self.rect.centerx   # chỗ đứng ban đầu, đi tuần quanh đây
        self.pause = random.uniform(0, 0.8)
        self.vx_now = 0.0

    is_boss = False
    is_elite = False          # True: quái tinh anh (đợt 3)
    tint = None
    is_summon = False         # True: quân do boss gọi, không tính vào số quái đã diệt
    telegraph = False         # True: đang gồng đòn (hiện dấu đỏ trên đầu)
    death_time, fade_start = 0.6, 0.5   # giây phát hoạt ảnh chết / bắt đầu mờ dần

    def pose(self):
        """(động tác, tiến độ) để vẽ; None = dùng cách chọn động tác cũ trong Game.draw."""
        return None

    def death_pose(self):
        return "death", min(1.0, self.dead_t / self.death_time)

    def draw_fx(self, canvas, cam):
        """Hiệu ứng vẽ thêm (tia laser...). Mặc định không có."""

    def patrol_move(self, solids, dt):
        """Đi qua đi lại quanh chỗ cũ, quay đầu khi hết đường, dừng một chút rồi đi tiếp."""
        if self.pause > 0:
            self.pause -= dt
            return 0.0
        offset = self.rect.centerx - self.home_x
        too_far = abs(offset) > self.cfg.get("patrol_range", 80) and offset * self.facing > 0
        if too_far or not self.ledge_ahead(solids):
            self.facing = -self.facing
            self.pause = 0.6
            return 0.0
        return self.facing * self.cfg.get("patrol", self.cfg["speed"] * 0.5)

    @property
    def dead(self):
        return self.hp <= 0

    def take_hit(self, dmg, direction):
        if self.dead:
            return False
        self.hp -= dmg
        self.flash = 0.15
        self.kvx = 120 * direction
        self.vy = -90
        if self.state in ("windup", "strike"):
            self.state, self.timer = "recover", 0.3
        return True

    def ledge_ahead(self, solids):
        x = self.rect.right + 3 if self.facing > 0 else self.rect.left - 5
        return pygame.Rect(x, self.rect.bottom + 1, 2, 8).collidelist(solids) != -1

    def front_rect(self, reach):
        left = self.rect.right if self.facing > 0 else self.rect.left - reach
        return pygame.Rect(left, self.rect.top, reach, self.rect.h)

    def update(self, game, dt):
        if self.dead:
            self.dead_t += dt
            self.step(0, dt, game.solids, game.width)
            return
        p, cfg = game.player, self.cfg
        dx = p.rect.centerx - self.rect.centerx
        dy = abs(p.rect.centery - self.rect.centery)
        gap = abs(dx) - (self.rect.w + p.rect.w) / 2
        vx = 0.0
        if cfg["kind"] == "ranged":
            self.cooldown -= dt
            if gap < cfg["range"] and dy < 70 and p.hp > 0:   # gần mới bắn, đứng lại bắn
                self.facing = 1 if dx > 0 else -1
                if self.cooldown <= 0.4 and self.state != "windup":
                    self.state, self.timer = "windup", 0.4
                if self.cooldown <= 0:
                    self.cooldown = 2.0
                    self.state = "patrol"
                    game.sfx.play("enemy_shoot")
                    game.bullets.append(Bullet(
                        self.rect.centerx + self.facing * 10, self.rect.top + 12,
                        self.facing * 150, 0, cfg["dmg"], (255, 170, 40), 2,
                        life=(cfg["range"] + 20) / 150))
            else:
                self.cooldown = max(self.cooldown, 0.6)
                self.state = "patrol"
                vx = self.patrol_move(game.solids, dt)
        elif self.state == "windup":
            self.timer -= dt
            if self.timer <= 0:
                self.state, self.timer, self.struck = "strike", 0.12, False
                game.sfx.play("enemy_attack")
        elif self.state == "strike":
            self.timer -= dt
            if not self.struck and self.front_rect(14).colliderect(p.rect):
                self.struck = True
                if p.hurt(cfg["dmg"], self.rect.centerx):
                    game.sparks(p.rect.centerx, p.rect.centery, (255, 80, 80))
            if self.timer <= 0:
                self.state, self.timer = "recover", 0.6
        elif self.state == "recover":
            self.timer -= dt
            if self.timer <= 0:
                self.state = "patrol"
        else:
            sees = gap < cfg["chase"] and dy < 60 and p.hp > 0
            if sees:
                self.facing = 1 if dx > 0 else -1
                if gap <= cfg["reach"]:
                    self.state, self.timer = "windup", 0.35
                elif not self.ledge_ahead(game.solids):
                    vx = 0.0
                else:
                    vx = self.facing * cfg["speed"] * 1.7
            else:
                vx = self.patrol_move(game.solids, dt)
        self.vx_now = vx
        wall = self.step(vx, dt, game.solids, game.width)
        if wall and self.state == "patrol":
            self.facing = -self.facing
            self.pause = 0.3


class Boss(Enemy):
    is_boss = True
    death_time, fade_start = 0.9, 1.0

    def __init__(self, box, sprite, cfg, key):
        super().__init__(box, sprite, cfg, key)
        self.state, self.timer = "idle", 1.5
        self.summoned = 0
        self.hit_done = False
        self.alert = False

    def take_hit(self, dmg, direction):
        if self.dead or self.state == "summon":
            return False
        self.hp -= dmg
        self.flash = 0.12
        self.alert = True
        return True

    def go(self, state, timer):
        self.state, self.timer, self.hit_done = state, timer, False

    def update(self, game, dt):
        if self.dead:
            self.dead_t += dt
            self.step(0, dt, game.solids, game.width)
            return
        p, cfg = game.player, self.cfg
        dx = p.rect.centerx - self.rect.centerx
        if abs(dx) < 300:
            self.alert = True
        if (cfg["summon"] and self.summoned < len(SUMMON_AT) and self.state != "summon"
                and self.hp <= self.max_hp * SUMMON_AT[self.summoned]):
            self.summoned += 1
            self.go("summon", 2.5)
        vx = 0.0
        self.timer -= dt
        if self.state == "summon":
            if self.timer <= 0:
                game.spawn_minions(self, 1 + self.summoned)
                self.go("idle", 1.0)
        elif self.state == "idle":
            self.facing = 1 if dx > 0 else -1
            if self.timer <= 0 and self.alert and p.hp > 0:
                options = []
                if abs(dx) < 70:
                    options = ["melee"]
                else:
                    if cfg["dash"]:
                        options.append("dash")
                    if cfg["shoot"]:
                        options.append("shoot")
                    options.append("walk")
                choice = random.choice(options)
                if choice == "walk":
                    self.go("walk", 1.2)
                else:
                    self.go("w_" + choice, 0.45 if choice != "dash" else 0.65)
            elif self.timer <= 0:
                self.timer = 0.5
        elif self.state == "walk":
            self.facing = 1 if dx > 0 else -1
            if self.ledge_ahead(game.solids) or abs(dx) < 50:
                vx = 0
            else:
                vx = self.facing * cfg["speed"]
            if self.timer <= 0:
                self.go("idle", 0.4)
        elif self.state == "w_melee":
            if self.timer <= 0:
                self.go("melee", 0.15)
        elif self.state == "melee":
            if not self.hit_done and self.front_rect(30).colliderect(p.rect):
                self.hit_done = True
                if p.hurt(cfg["dmg"], self.rect.centerx):
                    game.sparks(p.rect.centerx, p.rect.centery, (255, 80, 80))
            if self.timer <= 0:
                self.go("recover", 0.6)
        elif self.state == "w_dash":
            if self.timer <= 0:
                self.go("dash", 0.55)
        elif self.state == "dash":
            vx = self.facing * 250
            if not self.hit_done and self.rect.colliderect(p.rect):
                self.hit_done = True
                if p.hurt(cfg["dmg"], self.rect.centerx):
                    game.sparks(p.rect.centerx, p.rect.centery, (255, 80, 80))
            if self.timer <= 0:
                self.go("recover", 0.9)
        elif self.state == "w_shoot":
            if self.timer <= 0:
                for spread in (-40, 0, 40):
                    game.bullets.append(Bullet(
                        self.rect.centerx + self.facing * 16, self.rect.top + 18,
                        self.facing * 170, spread, cfg["dmg"], (255, 70, 70), 3, life=1.7))
                self.go("recover", 0.7)
        elif self.state == "recover":
            if self.timer <= 0:
                self.go("idle", 0.9)
        wall = self.step(vx, dt, game.solids, game.width)
        if wall and self.state == "dash":
            self.go("recover", 0.9)
