"""Chưởng của người chơi và đạn của quái / boss."""
import pygame

from dacvu.config import *
from dacvu.assets import *


def shot_spec(char):
    return SHOTS[char] if 0 <= char < len(SHOTS) else SHOTS[0]


class PlayerShot:
    """Chưởng của người chơi."""

    def __init__(self, x, y, vx, vy, spec, dmg, facing):
        self.x, self.y, self.vx, self.vy = float(x), float(y), vx, vy
        self.spec, self.dmg, self.facing = spec, dmg, facing
        self.life, self.age, self.hit = spec["life"], 0.0, set()
        self.left = spec["pierce"]

    @property
    def rect(self):
        r = self.spec["size"]
        return pygame.Rect(int(self.x) - r, int(self.y) - r, r * 2, r * 2)


_shot_art = {}


def shot_image(kind, size):
    """Hình vẽ sẵn (quay mặt sang phải) của chưởng loại wave."""
    if (kind, size) not in _shot_art:
        w, h = size * 2 + 6, size * 3 + 6
        img = pygame.Surface((w, h), pygame.SRCALPHA)
        glow = pygame.Surface((w, h), pygame.SRCALPHA)
        for surf, col, grow in ((glow, (80, 170, 255, 90), 3), (img, (200, 245, 255, 255), 0)):
            pygame.draw.ellipse(surf, col, (0, 0, w - 2 - 2 * (3 - grow), h))
            pygame.draw.ellipse(surf, (0, 0, 0, 0), (-w // 2 + grow + 2, 2, w - 2, h - 4))
        pygame.draw.ellipse(img, (90, 200, 255, 255), (w // 3, h // 5, w // 3, h * 3 // 5), 0)
        pygame.draw.ellipse(img, (0, 0, 0, 0), (-w // 2 + 4, 4, w - 2, h - 8))
        glow.blit(img, (0, 0))
        _shot_art[(kind, size)] = glow
    return _shot_art[(kind, size)]


class Bullet:
    def __init__(self, x, y, vx, vy, dmg, color, size, life=3.0, art=None):
        self.x, self.y, self.vx, self.vy = float(x), float(y), vx, vy
        self.dmg, self.color, self.size = dmg, color, size
        self.life = life          # số giây đạn bay được (tầm bắn = tốc độ x life)
        self.art = art            # (khóa ảnh, động tác, ảnh gốc quay sang trái?) hoặc None = chấm màu
        self.age = 0.0

    @property
    def rect(self):
        return pygame.Rect(int(self.x) - self.size, int(self.y) - self.size,
                           self.size * 2, self.size * 2)
