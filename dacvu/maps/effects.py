"""Hiệu ứng map: vòng lửa, khói, xích đung đưa, ánh sáng lò."""
import math
import random

import pygame


SWING_SIZE = 4             # đầu dưới lệch tối đa mấy pixel


SWING_PERIOD = 3.5         # số giây cho một lần đưa qua đưa lại


SMOKE_COLOR = (105, 92, 85)  # xám nâu; muốn giống hơi nước thì (235, 232, 225)


def glow_shade(layer_image, tw, th, only_green):
    """Tạo lớp tối phủ đúng lên các phần màu vàng, cam."""
    width, height = layer_image.get_size()
    green, filled = {}, set()
    for x in range(width):
        for y in range(height):
            r, g, b, a = layer_image.get_at((x, y))
            if a:
                cell = (x // tw, y // th)
                filled.add(cell)
                if g >= 30 and r < g * 0.6 and b < g * 0.8:
                    green[cell] = green.get(cell, 0) + 1

    shade = pygame.Surface((width, height), pygame.SRCALPHA)
    seen = set()
    for start in filled:
        if start in seen:
            continue
        # gom các ô dính liền nhau thành một vật thể
        group, stack = [], [start]
        seen.add(start)
        while stack:
            cx, cy = stack.pop()
            group.append((cx, cy))
            for near in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                if near in filled and near not in seen:
                    seen.add(near)
                    stack.append(near)
        if only_green and sum(green.get(c, 0) for c in group) < tw * th:
            continue  # không đủ màu xanh lá nên không phải lò
        for cx, cy in group:
            for x in range(cx * tw, min((cx + 1) * tw, width)):
                for y in range(cy * th, min((cy + 1) * th, height)):
                    r, g, b, a = layer_image.get_at((x, y))
                    if only_green:  # lò lớn: chỉ phần vàng, cam sáng
                        warm = r > 170 and g > 110 and b < g
                    else:  # layer Glow: tính cả vàng, cam sẫm
                        warm = r > 90 and r > b * 1.4 and g > b
                    if a and warm:
                        shade.set_at((x, y), (r // 5, g // 5, b // 5, 230))
    return shade


class Lava:
    """Vòng lửa: sóng sáng lan từ tâm, hơi nóng rung nhẹ, tàn lửa bay lên."""

    def __init__(self, image):
        self.rect = image.get_bounding_rect()
        self.base = image.subsurface(self.rect).copy()
        w, h = self.base.get_size()
        # bản trắng cùng hình dạng, để ánh sáng không tràn ra ngoài vòng tròn
        self.mask = pygame.mask.from_surface(self.base).to_surface(
            setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0))
        self.center = (w // 2, h)
        self.radius = int(math.hypot(w / 2, h))
        self.light = pygame.Surface((w, h), pygame.SRCALPHA)
        self.frame = pygame.Surface((w, h), pygame.SRCALPHA)
        self.embers = [self.new_ember(random.random()) for _ in range(45)]

    def new_ember(self, age):
        w, h = self.base.get_size()
        return [w / 2 + random.uniform(-w / 5, w / 5),  # vị trí x
                random.uniform(h * 0.55, h),            # vị trí y
                random.uniform(2.5, 5.0),               # thời gian sống
                age]                                    # tuổi (0 đến 1)

    def draw(self, canvas, cam_x, cam_y, seconds, dt):
        if not self.rect.width:
            return
        # 3 vòng sáng nối đuôi nhau lan từ tâm ra ngoài
        self.light.fill((0, 0, 0, 0))
        for i in range(3):
            step = (seconds / 3.6 + i / 3) % 1
            strength = math.sin(step * math.pi)
            for width, share in ((26, 0.35), (12, 0.65)):
                color = (int(75 * strength * share), int(45 * strength * share),
                         int(15 * strength * share), 255)
                ring = pygame.Surface(self.light.get_size(), pygame.SRCALPHA)
                radius = int(step * self.radius) + width // 2
                pygame.draw.circle(ring, color, self.center, radius, width)
                self.light.blit(ring, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
        self.light.blit(self.mask, (0, 0), special_flags=pygame.BLEND_RGB_MULT)

        lit = self.base.copy()
        lit.blit(self.light, (0, 0), special_flags=pygame.BLEND_RGB_ADD)

        # hơi nóng: mỗi dải 2 pixel lệch sang ngang một chút
        self.frame.fill((0, 0, 0, 0))
        w, h = lit.get_size()
        for y in range(0, h, 2):
            shift = round(math.sin(seconds * 3 + y * 0.12) * 1.2)
            self.frame.blit(lit, (shift, y), (0, y, w, 2))

        # tàn lửa bay lên và mờ dần
        for index, ember in enumerate(self.embers):
            ember[3] += dt / ember[2]
            if ember[3] >= 1:
                ember = self.embers[index] = self.new_ember(0)
            x, y, _, age = ember
            x += math.sin(seconds * 2 + index) * 4
            y -= age * h * 0.6
            alpha = int(255 * math.sin(age * math.pi))
            size = 2 if index % 3 else 3
            dot = pygame.Surface((size, size), pygame.SRCALPHA)
            dot.fill((255, 220 - int(130 * age), 80, alpha))
            self.frame.blit(dot, (int(x), int(y)))

        canvas.blit(self.frame, (self.rect.x - cam_x, self.rect.y - cam_y))


class Smoke:
    """Khói: các cụm tròn bay lên, to dần rồi mờ đi."""

    PUFFS = 9       # số cụm khói mỗi ống
    LIFE = 3.5      # giây
    HEIGHT = 48     # độ cao khói bay (pixel)

    def __init__(self, points):
        self.points = points

    def draw(self, canvas, cam_x, cam_y, seconds, dt):
        for number, (x, y) in enumerate(self.points):
            for i in range(self.PUFFS):
                age = (seconds / self.LIFE + i / self.PUFFS + number * 0.37) % 1
                radius = int(2 + 6 * age)
                alpha = int(170 * min(1, age * 6) * (1 - age))
                sway = math.sin(age * 5 + i * 2.4) * 3 * age + 10 * age * age
                puff = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
                pygame.draw.circle(puff, (*SMOKE_COLOR, alpha),
                                   (radius, radius), radius)
                canvas.blit(puff, (int(x + sway) - radius - cam_x,
                                   int(y - age * self.HEIGHT) - radius - cam_y))


class Chains:
    """Xích treo: đầu trên đứng yên, càng xuống dưới càng đung đưa."""

    def __init__(self, image, cells, tw, th):
        self.chains = []  # (ảnh, vị trí)
        left_cells = set(cells)
        while left_cells:  # gom các ô dính nhau thành một sợi
            stack = [left_cells.pop()]
            group = []
            while stack:
                cx, cy = stack.pop()
                group.append((cx, cy))
                for near in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if near in left_cells:
                        left_cells.remove(near)
                        stack.append(near)
            rects = [pygame.Rect(x * tw, y * th, tw, th) for x, y in group]
            area = rects[0].unionall(rects).clip(image.get_rect())
            piece = pygame.Surface(area.size, pygame.SRCALPHA)
            for rect in rects:
                piece.blit(image, (rect.x - area.x, rect.y - area.y), rect)
            self.chains.append((piece, area.topleft))

    def draw(self, canvas, cam_x, cam_y, seconds, dt):
        for piece, (left, top) in self.chains:
            width, height = piece.get_size()
            swing = math.sin(seconds * 2 * math.pi / SWING_PERIOD + left * 0.05)
            for y in range(0, height, 2):
                shift = round(swing * SWING_SIZE * y / height)
                canvas.blit(piece, (left + shift - cam_x, top + y - cam_y),
                            (0, y, width, 2))
