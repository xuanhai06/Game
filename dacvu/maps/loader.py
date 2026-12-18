"""Nạp map Tiled (.tmx): layer va chạm, gai, hiệu ứng; cùng các hằng số vật lý chung."""
import math
import random
import sys
from pathlib import Path

import pygame
import pytmx

from dacvu.maps.effects import *


MAPS = ["map_1.tmx", "map_2.tmx", "map_3.tmx"]


SCALE = 2.5            # độ phóng to (2 = nhỏ hơn, 3 = to hơn)


VIEW_W, VIEW_H = 480, 320  # vùng map nhìn thấy (30 x 20 ô)


SPEED = 100            # pixel/giây


GRAVITY = 900          # pixel/giây^2


JUMP_SPEED = 340       # nhảy cao khoảng 4 ô


PLAYER_W, PLAYER_H = 12, 24


COLLISION_LAYER = "Collision"


HAZARD_LAYER = "Hazard"    # chạm vào là chết


# layer mây tự trôi: tên layer (chữ thường) -> tốc độ pixel/giây
CLOUD_LAYERS = {"decorations": 6, "objects": 12}


PROPS_LAYER = "Props"      # trong layer này chỉ lò xanh lá tự phát sáng


GLOW_LAYER = "Glow"        # trong layer này mọi màu vàng/cam đều phát sáng


LAVA_LAYER = "Lava"        # vòng tròn lửa


CHAIN_LAYER = "Chain"      # dây xích đung đưa


ENTITY_LAYERS = ("enemy", "boss", "npc")  # chỉ để đánh dấu, game.py tự vẽ


ENTITY_IMAGES = {}         # hình của các layer trên, game.py lấy để làm hình tạm


SMOKE_LAYER = "Smoke"      # mỗi ô đánh dấu là một chỗ bốc khói (không hiện hình)


GLOW_PERIOD = 3.0          # số giây cho một lần tắt rồi sáng


def load_map(path):
    tmx = pytmx.load_pygame(str(path), pixelalpha=True)
    tw, th = tmx.tilewidth, tmx.tileheight
    width, height = tmx.width * tw, tmx.height * th
    ENTITY_IMAGES.clear()

    # các tấm ảnh xếp từ dưới lên: [ảnh, tốc độ trôi, loại]
    images = [[pygame.Surface((width, height), pygame.SRCALPHA), 0, ""]]
    solids = []
    hazards = []
    found = False

    for layer in tmx.layers:
        if not isinstance(layer, pytmx.TiledTileLayer):
            continue
        if layer.name.lower() == COLLISION_LAYER.lower():
            found = True
            solids = [pygame.Rect(x * tw, y * th, tw, th)
                      for x, y, gid in layer.iter_data() if gid]
        if layer.name.lower() == HAZARD_LAYER.lower():
            # chỉ tính nửa dưới của ô, đúng chỗ có mũi gai
            hazards = [pygame.Rect(x * tw, y * th + th // 2, tw, th - th // 2)
                       for x, y, gid in layer.iter_data() if gid]
        if layer.name.lower() == SMOKE_LAYER.lower():
            # khói bắt đầu từ giữa cạnh dưới của ô đánh dấu
            points = [(x * tw + tw // 2, (y + 1) * th)
                      for x, y, gid in layer.iter_data() if gid]
            images.append([Smoke(points), 0, "smoke"])
            images.append([pygame.Surface((width, height), pygame.SRCALPHA), 0, ""])
            continue
        if layer.name.lower() in ENTITY_LAYERS:
            picture = pygame.Surface((width, height), pygame.SRCALPHA)
            for x, y, tile in layer.tiles():
                picture.blit(tile, (x * tw, (y + 1) * th - tile.get_height()))
            ENTITY_IMAGES[layer.name.lower()] = picture
            continue
        # vẽ mọi layer đang bật con mắt trong Tiled (kể cả Collision)
        if layer.visible:
            name = layer.name.lower()
            speed = CLOUD_LAYERS.get(name, 0)
            glow = name in (PROPS_LAYER.lower(), GLOW_LAYER.lower())
            lava = name == LAVA_LAYER.lower()
            chain = name == CHAIN_LAYER.lower()
            # mây, lò, đèn, lửa cần tấm ảnh riêng
            if speed or glow or lava or chain or images[-1][1] or images[-1][2]:
                images.append([pygame.Surface((width, height), pygame.SRCALPHA),
                               speed, ""])
            image = images[-1][0]
            for x, y, tile in layer.tiles():
                # canh theo đáy ô, giống cách Tiled vẽ
                image.blit(tile, (x * tw, (y + 1) * th - tile.get_height()))
            if lava:
                images[-1] = [Lava(image), 0, "lava"]
            if chain:
                cells = [(x, y) for x, y, gid in layer.iter_data() if gid]
                images[-1] = [Chains(image, cells, tw, th), 0, "chain"]
                images.append([pygame.Surface((width, height), pygame.SRCALPHA), 0, ""])
            if glow:
                only_green = name == PROPS_LAYER.lower()
                images.append([glow_shade(image, tw, th, only_green), 0, "glow"])

    if not found:
        print(f"CHÚ Ý: chưa có layer '{COLLISION_LAYER}', tạm dùng sàn ở đáy map.")
        solids = [pygame.Rect(0, height - th, width, th)]

    return images, solids, hazards, width, height
