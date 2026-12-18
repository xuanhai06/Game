"""Chạy thử map Tiled.

Cài đặt:  pip install pygame pytmx
Chạy:     python test_map.py            (bắt đầu từ map_1.tmx)
          python test_map.py map_3.tmx  (vào thẳng map 3)
Đi hết mép phải của map thì sang map kế tiếp.

Phím: A/D hoặc mũi tên = đi | Space/W/Lên = nhảy
      1/2/3 = chọn map | R = nạp lại map | H = hiện vùng va chạm | Esc = thoát


(Phần nạp map và hiệu ứng nằm ở dacvu/maps/loader.py và dacvu/maps/effects.py)
"""
import math
import random
import sys
from pathlib import Path

import pygame
import pytmx

from dacvu.maps.loader import *
from dacvu.maps.loader import SCALE  # noqa: F401


def main():
    folder = Path(__file__).parent
    paths = [folder / name for name in MAPS]
    level = 0
    if len(sys.argv) > 1:
        chosen = Path(sys.argv[1])
        if chosen.name in MAPS:
            level = MAPS.index(chosen.name)
        paths[level] = chosen
    if not paths[level].exists():
        sys.exit(f"Không tìm thấy file map: {paths[level].resolve()}")

    pygame.init()
    pygame.display.set_mode((1, 1))  # pytmx cần có cửa sổ trước khi nạp ảnh

    def open_map(index):
        data = load_map(paths[index])
        width, height = data[3], data[4]
        size = (int(min(width, VIEW_W) * SCALE), int(min(height, VIEW_H) * SCALE))
        screen = pygame.display.get_surface()
        if screen.get_size() != size:
            screen = pygame.display.set_mode(size)
        pygame.display.set_caption(f"Test map - {paths[index].name}")
        canvas = pygame.Surface((int(size[0] / SCALE), int(size[1] / SCALE)))
        return (*data, screen, canvas)

    images, solids, hazards, width, height, screen, canvas = open_map(level)
    clock = pygame.time.Clock()

    def spawn():
        # đứng trên mặt đất dưới cùng, tính từ mép trái sang
        for x in range(8, width - PLAYER_W, 8):
            player = pygame.Rect(x, 0, PLAYER_W, PLAYER_H)
            ground = height
            for solid in sorted(solids, key=lambda r: -r.bottom):
                if solid.left < player.right and solid.right > player.left:
                    if solid.bottom >= ground:
                        ground = min(ground, solid.top)
            player.bottom = ground
            if ground < height and player.collidelist(solids) == -1:
                return player
        return pygame.Rect(24, 0, PLAYER_W, PLAYER_H)

    player = spawn()
    vy = 0.0
    px, py = float(player.x), float(player.y)
    on_ground = False
    show_boxes = False
    running = True

    while running:
        dt = min(clock.tick(60) / 1000, 1 / 30)
        jump = False
        go_to = None  # số thứ tự map cần mở

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key in (pygame.K_SPACE, pygame.K_w, pygame.K_UP):
                    jump = True
                elif event.key == pygame.K_h:
                    show_boxes = not show_boxes
                elif event.key == pygame.K_r:
                    go_to = level
                elif pygame.K_1 <= event.key < pygame.K_1 + len(paths):
                    go_to = event.key - pygame.K_1

        keys = pygame.key.get_pressed()
        direction = ((keys[pygame.K_d] or keys[pygame.K_RIGHT])
                     - (keys[pygame.K_a] or keys[pygame.K_LEFT]))

        if jump and on_ground:
            vy = -JUMP_SPEED

        # va chạm theo trục ngang
        px = max(0.0, min(px + direction * SPEED * dt, width - PLAYER_W))
        player.x = round(px)
        for solid in solids:
            if player.colliderect(solid):
                if direction > 0:
                    player.right = solid.left
                elif direction < 0:
                    player.left = solid.right
                px = float(player.x)

        # va chạm theo trục dọc
        vy += GRAVITY * dt
        py += vy * dt
        player.y = round(py)
        on_ground = False
        for solid in solids:
            if player.colliderect(solid):
                if vy > 0:
                    player.bottom = solid.top
                    on_ground = True
                elif vy < 0:
                    player.top = solid.bottom
                py, vy = float(player.y), 0.0
        # đứng yên trên sàn (chưa chồng lên ô nào trong khung hình này)
        if not on_ground and vy >= 0:
            on_ground = any(player.move(0, 1).colliderect(s) for s in solids)

        # chạm gai hoặc rơi khỏi map thì chết, chơi lại từ đầu
        if player.collidelist(hazards) != -1 or player.top > height:
            player = spawn()
            px, py, vy = float(player.x), float(player.y), 0.0

        # đi hết mép phải thì qua map tiếp theo
        if direction > 0 and player.right >= width - 1:
            go_to = (level + 1) % len(paths)

        if go_to is not None:
            if paths[go_to].exists():
                try:
                    (images, solids, hazards, width, height,
                     screen, canvas) = open_map(go_to)
                    level = go_to
                    player = spawn()
                    px, py, vy = float(player.x), float(player.y), 0.0
                except Exception as error:
                    print("Lỗi khi nạp map:", error)
            else:
                print("Không tìm thấy file map:", paths[go_to])

        # camera đi theo nhân vật, không vượt ra ngoài map
        view_w, view_h = canvas.get_size()
        cam_x = max(0, min(player.centerx - view_w // 2, width - view_w))
        cam_y = max(0, min(player.centery - view_h // 2, height - view_h))

        canvas.fill((0, 0, 0))
        seconds = pygame.time.get_ticks() / 1000
        # 0 = sáng hẳn, 1 = tắt hẳn, đổi từ từ
        dark = (1 - math.cos(seconds * 2 * math.pi / GLOW_PERIOD)) / 2
        for image, speed, kind in images:
            if kind in ("lava", "smoke", "chain"):
                image.draw(canvas, cam_x, cam_y, seconds, dt)
                continue
            if kind == "glow":
                image.set_alpha(int(dark * 255))
            if speed:  # trôi sang trái, hết thì lặp lại
                shift = int(seconds * speed) % width
                canvas.blit(image, (-cam_x - shift, -cam_y))
                canvas.blit(image, (-cam_x - shift + width, -cam_y))
            else:
                canvas.blit(image, (-cam_x, -cam_y))
        pygame.draw.rect(canvas, (200, 40, 40), player.move(-cam_x, -cam_y))
        if show_boxes:
            for solid in solids:
                pygame.draw.rect(canvas, (0, 255, 0), solid.move(-cam_x, -cam_y), 1)
        if show_boxes:
            for hazard in hazards:
                pygame.draw.rect(canvas, (255, 0, 255),
                                 hazard.move(-cam_x, -cam_y), 1)
        pygame.transform.scale(canvas, screen.get_size(), screen)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
