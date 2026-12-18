"""Vàng, vật phẩm rơi và dùng vật phẩm."""
import math
import random

import pygame

from dacvu.config import *
from dacvu.assets import *
from dacvu.weapon_fx import *
from dacvu.sound import *
from dacvu.maps.tiled_entities import *
from dacvu.input_keys import *
from dacvu.entities import *


class DropsMixin:
    """Vàng, vật phẩm rơi và dùng vật phẩm."""

    def item_color(self, key):
        return next((it[4] for it in ITEMS if it[0] == key), (255, 255, 255))

    def roll_drop(self, enemy):
        """Quyết định quái vừa chết có rơi vật phẩm không; boss thì chắc chắn rơi."""
        x, y = enemy.rect.centerx, enemy.rect.top
        if enemy.is_boss:
            for key in BOSS_DROPS + (random.choice(list(DROP_WEIGHTS)),):
                self.item_drops.append(ItemDrop(x + random.randint(-14, 14), y, key))
            return
        if getattr(enemy, "is_elite", False):         # tinh anh: chắc chắn rơi 2 vật phẩm
            for key in ("hp_b", random.choice(list(DROP_WEIGHTS))):
                self.item_drops.append(ItemDrop(x + random.randint(-12, 12), y, key))
            return
        if getattr(enemy, "is_summon", False):        # quân tiếp viện không rơi (tránh cày đồ)
            return
        low = self.player.hp <= self.max_hp() * 0.4
        chance = DROP_CHANCE_LOW_HP if low else DROP_CHANCE
        self.drop_miss += 1
        if self.drop_miss < DROP_PITY and random.random() >= chance:
            return
        self.drop_miss = 0
        weights = dict(DROP_WEIGHTS)
        if low:                                       # sắp chết: ưu tiên bình máu và thức ăn
            for key in ("hp_s", "hp_b", "food"):
                weights[key] *= 2.5
        key = random.choices(list(weights), list(weights.values()))[0]
        self.item_drops.append(ItemDrop(x, y, key))

    def update_item_drops(self, dt):
        p = self.player
        for d in list(self.item_drops):
            d.age += dt
            d.full_t = max(0.0, d.full_t - dt)
            d.step(0, dt, self.solids, self.width)
            if d.age > DROP_LIFE:
                self.item_drops.remove(d)
                continue
            if d.age > 0.45 and d.rect.inflate(12, 12).colliderect(p.rect) and p.hp > 0:
                name = next(it[1] for it in ITEMS if it[0] == d.key)
                if self.bag.get(d.key, 0) >= self.bag_max():
                    if d.full_t <= 0:
                        self.popup(d.rect.centerx, d.rect.top - 6, f"Túi đầy: {name}",
                                   (200, 200, 210), 14)
                        d.full_t = 1.5
                    continue
                self.bag[d.key] = self.bag.get(d.key, 0) + 1
                self.item_drops.remove(d)
                self.sfx.play("buy", min_gap=0.1)
                self.popup(d.rect.centerx, d.rect.top - 6, f"+1 {name}", self.item_color(d.key), 14)
                self.save()

    def draw_item_drops(self, canvas, cam_x, cam_y, seconds):
        for d in self.item_drops:
            left = DROP_LIFE - d.age
            if left < 3.0 and int(seconds * 8) % 2:        # sắp biến mất: chớp
                continue
            color = self.item_color(d.key)
            bob = math.sin(seconds * 5 + d.rect.x) * 1.5
            cx, cy = d.rect.centerx - cam_x, d.rect.centery - cam_y + bob
            glow = pygame.Surface((28, 28), pygame.SRCALPHA)
            pulse = 0.5 + 0.5 * math.sin(seconds * 4 + d.rect.x)
            pygame.draw.circle(glow, color + (int(60 + 50 * pulse),), (14, 14), 13)
            canvas.blit(glow, (cx - 14, cy - 14))
            icon = item_icon(d.key, color, 14)
            canvas.blit(icon, (cx - 7, cy - 7))

    def drop_gold(self, x, y, value):
        count = min(value, 8)
        base, extra = divmod(value, count)
        for i in range(count):
            self.coins.append(Coin(x, y, base + (1 if i < extra else 0)))

    def gesture_heal(self, keys, empty_msg):
        """Cử chỉ hồi (HP / MP / giáp): dùng món đầu tiên còn trong túi trong danh sách keys, hết thì báo."""
        for key in keys:
            if self.bag.get(key, 0) > 0:
                self.use_item(key)
                return
        p = self.player
        self.popup(p.rect.centerx, p.rect.top - 6, empty_msg, (255, 200, 120), 14)

    def use_item(self, key):
        if self.bag.get(key, 0) <= 0:
            return
        p = self.player
        if key in ("hp_s", "hp_b", "food"):
            heal = {"hp_s": 30, "hp_b": 80, "food": 10}[key]
            full_hp = p.hp >= self.max_hp()
            if key == "food":                              # thức ăn: hồi 10 máu + mana
                if full_hp and p.mana >= p.mana_max:
                    return
                p.hp = min(self.max_hp(), p.hp + heal)
                p.mana = min(p.mana_max, p.mana + MANA_FOOD)
                self.popup(p.rect.centerx, p.rect.top - 6, f"+{MANA_FOOD} MP", (120, 170, 255), 14)
            else:
                if full_hp:
                    return
                p.hp = min(self.max_hp(), p.hp + heal)
        elif key == "speed":
            p.speed_t = 15.0
        elif key == "power":
            p.power_t = 15.0
        elif key == "shield":
            p.shield = True                                           # chặn 1 lần sát thương
            p.armor_hp = min(p.armor_max, p.armor_hp + ARMOR_ITEM_RESTORE)  # và hồi độ bền giáp
        self.sfx.play("use_item")
        self.bag[key] -= 1
        self.save()
