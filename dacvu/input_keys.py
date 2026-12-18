"""Gộp phím bấm với hướng đi từ cử chỉ tay."""
import pygame

from dacvu.config import *


class MixedKeys:
    """Gộp phím bấm với hướng đi từ cử chỉ tay (move: -1 trái, 1 phải)."""

    def __init__(self, keys, move):
        self.keys, self.move = keys, move

    def __getitem__(self, k):
        if k in (pygame.K_d, pygame.K_RIGHT):
            return bool(self.keys[k]) or self.move > 0
        if k in (pygame.K_a, pygame.K_LEFT):
            return bool(self.keys[k]) or self.move < 0
        return self.keys[k]
