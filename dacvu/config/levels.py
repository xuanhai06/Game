"""Tên màn, ảnh thẻ chọn màn, chấm sao, nhiệm vụ từng màn, vị trí NPC."""

import pygame
from dacvu.config.paths import *


# ---------------------------------------------------------------- MÀN CHỌN + CHẤM SAO
LEVEL_NAMES = ["Khu nhà máy", "Hầm kho", "Lò năng lượng"]

LEVEL_THUMBS = ["man_1.png", "man_2.png", "man_3.png"]      # ảnh cảnh của từng thẻ, để trong thư mục "Giao Dien"
STAR_HP_RATIO = 0.5        # qua màn mà còn từ 50% máu trở lên: được 2 sao
STAR_COMBO = 10            # ...và combo cao nhất từ 10 đòn trở lên: được 3 sao (còn lại: 1 sao)
STAR_GOLD = (20, 50, 100)  # vàng thưởng cho 1 / 2 / 3 sao
STAR_FIRST_MULT = 2        # lần đầu qua màn: nhân đôi vàng thưởng
NPC_FROM_LAYER = False              # False: bỏ qua layer NPC trong Tiled, luôn tự đặt NPC bằng code (npc1/npc2/npc3)
NPC_DEFAULT_X = 60                 # map KHÔNG có layer NPC: NPC tự đứng ở mặt đất đầu tiên từ cột x này trở đi

OBJECTIVES = ["Tiêu diệt boss Đao Phủ Hắc Thiết", "Tiêu diệt boss Cự Thạch Khôi",
              "Tiêu diệt boss Hỏa Ma Nhầy"]       # tên boss: sửa cùng tên ở BOSSES phía trên
