"""Lưu / nạp save.json và các chỉ số theo nâng cấp."""
import json

import pygame

from dacvu.config import *
from dacvu.assets import *
from dacvu.weapon_fx import *
from dacvu.sound import *
from dacvu.maps.tiled_entities import *
from dacvu.input_keys import *
from dacvu.entities import *


class SaveMixin:
    """Lưu / nạp save.json và các chỉ số theo nâng cấp."""

    # ------------------------------------------------ lưu game
    def load_save(self):
        self.gold = START_GOLD
        self.owned = [True, True, True]
        self.char = 0
        self.volume = 7
        self.bag = {item[0]: 0 for item in ITEMS}
        self.upgrades = {u[0]: 0 for u in UPGRADES}
        self.stars = [0] * len(LEVEL_NAMES)      # số sao cao nhất đã đạt của từng màn
        try:
            data = json.loads(SAVE_FILE.read_text(encoding="utf-8"))
            self.gold = int(data.get("gold", self.gold))
            self.volume = max(0, min(10, int(data.get("volume", self.volume))))
            self.owned = [True, True, True]      # mọi skin dùng được, không cần mua
            self.char = int(data.get("char", 0))
            if not 0 <= self.char < len(CHARS):
                self.char = 0
            self.upgrades.update({k: max(0, min(UPGRADE_MAX, int(v)))
                                  for k, v in data.get("upgrades", {}).items() if k in self.upgrades})
            self.bag.update({k: min(self.bag_max(), int(v))
                             for k, v in data.get("bag", {}).items() if k in self.bag})
            for i, value in enumerate(list(data.get("stars", []))[:len(self.stars)]):
                self.stars[i] = max(0, min(3, int(value)))
        except (OSError, ValueError, TypeError):
            pass

    def max_hp(self, extra=0):
        return round((PLAYER_HP + UPGRADE_HP * (self.upgrades["hp"] + extra)) * CHARS[self.char]["hp"])

    def mana_cap(self, extra=0):
        return round((MANA_MAX + UPGRADE_MANA * (self.upgrades["mana"] + extra)) * CHARS[self.char]["mana"])

    def bag_max(self):
        return BAG_MAX + UPGRADE_BAG * self.upgrades["bag"]

    def armor_cap(self, extra=0):
        """Độ bền giáp tối đa theo cấp nâng cấp."""
        return ARMOR_BASE + UPGRADE_ARMOR * (self.upgrades["def"] + extra)

    def dmg_mult(self):
        return 1.0 + UPGRADE_DMG * self.upgrades["dmg"]

    def cd_mult(self):
        return max(0.3, 1.0 - UPGRADE_CD * self.upgrades["cd"])

    def upgrade_cost(self, key):
        return UPGRADE_BASE + UPGRADE_STEP * self.upgrades[key]

    def upgrade_text(self, key):
        """Mô tả hiệu quả: giá trị hiện tại -> giá trị sau khi nâng."""
        lv = self.upgrades[key]
        if key == "hp":
            return f"HP tối đa: {self.max_hp()} -> {self.max_hp(1)}"
        if key == "mana":
            return f"MP tối đa: {self.mana_cap()} -> {self.mana_cap(1)}"
        if key == "def":
            return f"Độ bền giáp tối đa: {self.armor_cap()} -> {self.armor_cap(1)}"
        if key == "dmg":
            return f"Sát thương: +{round(UPGRADE_DMG * 100 * lv)}% -> +{round(UPGRADE_DMG * 100 * (lv + 1))}%"
        if key == "cd":
            return f"Hồi chưởng: -{round(UPGRADE_CD * 100 * lv)}% -> -{round(UPGRADE_CD * 100 * (lv + 1))}%"
        return f"Mỗi loại chứa: {self.bag_max()} -> {self.bag_max() + UPGRADE_BAG}"

    def apply_upgrades(self):
        """Đặt lại chỉ số người chơi theo nâng cấp (gọi khi vào màn và sau khi nâng)."""
        self.player.up_dmg = self.dmg_mult()
        self.player.armor_max = float(self.armor_cap())
        self.player.armor_hp = min(self.player.armor_hp, self.player.armor_max)
        self.player.mana_max = float(self.mana_cap())

    def save(self):
        try:
            SAVE_FILE.write_text(json.dumps(
                dict(gold=self.gold, owned=self.owned, char=self.char, bag=self.bag,
                     volume=self.volume, stars=self.stars, upgrades=self.upgrades),
                ensure_ascii=False), encoding="utf-8")
        except OSError:
            pass
