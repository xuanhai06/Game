"""Hiệu ứng cú đánh: vung vũ khí và vệt chém."""
import math

import pygame

from dacvu.config import *
from dacvu.assets import *


def attack_time(kind):
    """Tổng thời gian của một cú đánh: J ('punch') nhanh, K ('kick') chậm."""
    return PUNCH_TIME if kind == "punch" else KICK_TIME


def draw_weapon(canvas, p, cam, progress, up=False):
    """Vẽ vũ khí trong tay, xoay theo cú vung (progress 0..1)."""
    image = weapon_image()
    if image is None:
        return
    width, height = image.get_size()
    grip = (WEAPON_GRIP[0] * WEAPON_SCALE, WEAPON_GRIP[1] * WEAPON_SCALE)
    tip = (WEAPON_TIP[0] * WEAPON_SCALE, WEAPON_TIP[1] * WEAPON_SCALE)
    base = math.degrees(math.atan2(grip[1] - tip[1], tip[0] - grip[0]))   # hướng chuôi -> mũi
    start, end = WEAPON_SWING
    if up:                                   # chém hất lên: vung ngược từ dưới lên
        start, end = end, start
    k = min(1.0, max(0.0, progress / 0.85))
    k = k * k * (3 - 2 * k)                                                # vung mượt
    angle = start + (end - start) * k
    if p.facing < 0:
        image = pygame.transform.flip(image, True, False)
        grip = (width - grip[0], grip[1])
        base, angle = 180 - base, 180 - angle
    turn = angle - base
    rad = math.radians(turn)
    vx, vy = grip[0] - width / 2, grip[1] - height / 2        # chuôi so với tâm ảnh
    rx = vx * math.cos(rad) + vy * math.sin(rad)
    ry = -vx * math.sin(rad) + vy * math.cos(rad)
    rotated = pygame.transform.rotate(image, turn)
    hand = (p.rect.centerx + p.facing * WEAPON_HAND[0] - cam[0],
            p.rect.bottom - WEAPON_HAND[1] - cam[1])
    canvas.blit(rotated, rotated.get_rect(center=(round(hand[0] - rx), round(hand[1] - ry))))


def draw_slash(canvas, p, cam):
    """Vệt chém chạy trước mặt nhân vật theo nhịp cú đánh."""
    frames = anim_frames("weapon", "slash")
    if not frames or not p.atk or not (p.atk[0] == "punch" or has_weapon()):
        return
    scale_t = attack_time(p.atk[0]) / 0.32          # vệt chém co giãn theo tốc độ cú đánh
    start, end = SLASH_TIME[0] * scale_t, SLASH_TIME[1] * scale_t
    t = p.atk[1]
    if not start <= t <= end:
        return
    image = frames[min(len(frames) - 1, int((t - start) / (end - start) * len(frames)))]
    image = scaled(image, SLASH_SCALE)
    if (p.facing < 0) != SLASH_FACES_LEFT:
        image = pygame.transform.flip(image, True, False)
    if p.atk[0] == "kick":                   # chém hất lên: lật vệt chém theo chiều dọc
        image = pygame.transform.flip(image, False, True)
    center = (p.rect.centerx + p.facing * SLASH_OFFSET[0] - cam[0],
              p.rect.bottom - SLASH_OFFSET[1] - cam[1])
    canvas.blit(image, image.get_rect(center=(round(center[0]), round(center[1]))))
