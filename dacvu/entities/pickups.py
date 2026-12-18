"""Vàng và vật phẩm rơi trên đất."""
import random

import pygame

from dacvu.config import *
from dacvu.assets import *
from dacvu.entities.actor import *


class Coin(Actor):
    def __init__(self, x, y, value):
        super().__init__(pygame.Rect(x - 4, y - 4, 8, 8))
        self.value = value
        self.vy = -150.0
        self.kvx = random.uniform(-70, 70)
        self.age = 0.0


class ItemDrop(Actor):
    """Vật phẩm quái đánh rơi: nảy lên, rơi xuống đất, nhấp nhô; chạm vào để nhặt vào túi."""

    def __init__(self, x, y, key):
        super().__init__(pygame.Rect(x - 6, y - 6, 12, 12))
        self.key = key
        self.vy = -190.0
        self.kvx = random.uniform(-60, 60)
        self.age = 0.0
        self.full_t = 0.0              # chống báo "túi đầy" liên tục
