"""Người chơi: máu, mana, giáp, đòn đánh."""
import pygame

from dacvu.maps import loader as tm
from dacvu.config import *
from dacvu.assets import *
from dacvu.weapon_fx import *
from dacvu.entities.actor import *


class Player(Actor):
    def __init__(self, box, char):
        super().__init__(box)
        self.char = char
        self.hp = PLAYER_HP
        self.inv = 0.0
        self.atk = None          # [tên đòn, thời gian đã qua]
        self.hit_ids = set()
        self.shield = False
        self.speed_t = 0.0
        self.power_t = 0.0
        self.moving = False
        self.up_dmg = 1.0       # hệ số sát thương từ nâng cấp
        self.armor_max = float(ARMOR_BASE)   # độ bền giáp tối đa (tăng theo nâng cấp)
        self.armor_hp = self.armor_max       # độ bền giáp hiện tại: bị quái đánh thì mòn, vào màn mới đầy lại
        self.mana_max = float(MANA_MAX)   # mana tối đa (tăng theo nâng cấp)
        self.mana = float(MANA_MAX)
        self.mana_t = 0.0       # đếm giờ tới lần tự hồi mana kế tiếp
        self.mana_warn = 0.0    # giây còn lại của hiệu ứng báo hết mana (thanh nhấp nháy đỏ)
        self.shot_cd = 0.0      # giây còn lại tới khi bắn được chưởng tiếp
        self.cast_t = 0.0       # giây còn lại của động tác ra chưởng

    @property
    def power(self):
        return CHARS[self.char]["power"] * (1.5 if self.power_t > 0 else 1.0) * self.up_dmg

    @property
    def armor(self):
        """DEF hiện tại: giáp của nhân vật (tối đa DEF_CAP), yếu dần theo độ bền giáp còn lại."""
        full = min(DEF_CAP, CHARS[self.char].get("armor", 0.0))
        return full * (self.armor_hp / self.armor_max)

    def start_attack(self, kind):
        if self.atk is None:
            self.atk = [kind, 0.0]
            self.hit_ids = set()

    def attack_rect(self):
        """Vùng đánh trúng, chỉ có trong khoảng giữa của cú đánh."""
        if self.atk is None:
            return None
        kind, t = self.atk
        if has_weapon():                     # chém xuống / hất lên cùng nhịp và tầm
            start, end, _ = PUNCH_HIT if kind == "punch" else KICK_HIT
            width = WEAPON_REACH + (0 if kind == "punch" else 14)
            top = 8 if kind == "punch" else 14
        elif kind == "punch":
            start, end, width = PUNCH_HIT
            top = 8
        else:
            (start, end, width), top = KICK_HIT, PH // 2
        if not start <= t <= end:
            return None
        left = self.rect.right if self.facing > 0 else self.rect.left - width
        return pygame.Rect(left, self.rect.top + top, width, 14)

    def hurt(self, dmg, src_x):
        if self.inv > 0 or self.hp <= 0:
            return False
        self.inv = 0.9
        self.flash = 0.2
        if self.shield:
            self.shield = False
            return False
        dmg = max(1, round(dmg * (1.0 - self.armor)))   # DEF (giáp) giảm sát thương
        self.armor_hp = max(0.0, self.armor_hp - ARMOR_LOSS_PER_HIT)   # trúng đòn: giáp mòn một chút
        self.hp = max(0, self.hp - dmg)
        self.kvx = 170 * (1 if self.rect.centerx >= src_x else -1)
        self.vy = -160
        return True

    def update(self, dt, game, keys, jump):
        self.inv = max(0.0, self.inv - dt)
        self.shot_cd = max(0.0, self.shot_cd - dt)
        self.mana_warn = max(0.0, self.mana_warn - dt)
        if MANA_REGEN_EVERY > 0 and self.mana < self.mana_max:   # tự hồi từng đợt: mỗi 2 giây +2 mana
            self.mana_t += dt
            if self.mana_t >= MANA_REGEN_EVERY:
                self.mana_t -= MANA_REGEN_EVERY
                self.mana = min(self.mana_max, self.mana + MANA_REGEN_AMOUNT)
        else:
            self.mana_t = 0.0
        self.cast_t = max(0.0, self.cast_t - dt)
        self.speed_t = max(0.0, self.speed_t - dt)
        self.power_t = max(0.0, self.power_t - dt)
        direction = ((keys[pygame.K_d] or keys[pygame.K_RIGHT])
                     - (keys[pygame.K_a] or keys[pygame.K_LEFT]))
        speed = (tm.SPEED * CHARS[self.char]["speed"]
                 * (1.5 if self.speed_t > 0 else 1.0))
        self.moving = bool(direction)
        if self.atk is not None:
            self.atk[1] += dt
            if self.atk[1] >= attack_time(self.atk[0]):
                self.atk = None
            direction *= 0.35
        elif direction:
            self.facing = 1 if direction > 0 else -1
        if jump and self.on_ground:
            self.vy = -tm.JUMP_SPEED
            game.sfx.play("jump")
        self.step(direction * speed, dt, game.solids, game.width)
