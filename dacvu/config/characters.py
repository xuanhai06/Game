"""Nhân vật chơi được (CHARS), skin, tỉ lệ ảnh và các loại chưởng (SHOTS)."""

import pygame
from dacvu.config.player_stats import *


ART_FACES_LEFT = False             # đổi True nếu hình gốc quay mặt sang trái
FPS_ANIM = 10                      # tốc độ phát hoạt ảnh
FRAME_W = {}                       # ví dụ {"agent1_run": 48} nếu khung không vuông

# Chỉ số mỗi nhân vật (đều là hệ số nhân so với mức chuẩn của Ninja):
#   power = sát thương   hp = máu tối đa   mana = MP tối đa   armor = giáp (phần sát thương được giảm, 0.3 = giảm 30%)
CHARS = [
    dict(name="Ninja", price=0, speed=1.0, power=1.0, hp=1.0, mana=1.0, armor=0.0,
         color=(205, 45, 45)),                                    # cân bằng
    dict(name="Kiếm sĩ áo choàng", price=0, speed=1.0, power=1.5, hp=0.7, mana=1.6, armor=0.0,
         color=(50, 130, 225)),                                   # đánh đau, máu ít, nhiều MP
    dict(name="Quỷ đêm", price=0, speed=1.0, power=0.7, hp=1.5, mana=1.0, armor=0.3,
         color=(235, 185, 35)),                                   # đánh yếu, trâu, giáp cao
]

# Nhân vật chính: tên bộ ảnh dùng chung cho cả 3 nhân vật (ninja_idle_1.png ...).
# Để PLAYER_ART = "" thì dùng agent1_..., agent2_..., agent3_... như trước.
PLAYER_ART = "ninja"

# Skin chọn được trong menu "Chọn nhân vật" (theo thứ tự CHARS). Mỗi skin = một bộ ảnh
# <tên>_idle_1.png, <tên>_run_1.png ... giống bộ ninja_*. Chưa có ảnh thì tạm dùng ninja nhuộm màu.
SKIN_ART = [PLAYER_ART, "hero2", "hero3"]

SKIN_TINT = {"hero2": (130, 170, 255), "hero3": (255, 215, 110)}   # màu nhuộm tạm (R, G, B)
SPRITE_ANCHOR_X = {"ninja": 25}   # hoành độ giữa thân trong khung ảnh
SPRITE_SCALE = {"ninja": 1.0, "hero2": 1.4, "hero3": 1.4}   # phóng to/nhỏ ảnh nhân vật (1.0 = nguyên bản)

# ---------------------------------------------------------------- CHƯỞNG (bắn bằng phím L)
# Mỗi nhân vật (theo thứ tự CHARS) một kiểu chưởng riêng. Sửa số ở đây để cân bằng.
#   cd: giây hồi giữa hai lần bắn | speed: tốc độ bay (px/giây) | life: giây bay (tầm = speed x life)
#   dmg: sát thương (nhân sức mạnh nhân vật) | pierce: xuyên được bao nhiêu quái (0 = trúng là tan)
#   count/spread: số phát bắn một lần / độ xòe quạt (radian) | splash: (bán kính, sát thương) nổ lan
#   size: nửa kích thước hộp trúng | recoil: giây làm động tác ra đòn
SHOTS = [
    dict(name="Phi tiêu", kind="star", cd=0.55, speed=340, life=0.75, dmg=1.0, pierce=0,
         count=3, spread=0.13, size=4, recoil=0.25, color=(225, 235, 255), mana=MANA_SHOT),
    dict(name="Kiếm khí", kind="wave", cd=1.0, speed=260, life=1.1, dmg=2.0, pierce=99,
         count=1, spread=0.0, size=9, recoil=0.3, color=(110, 210, 255), mana=MANA_SHOT),
    dict(name="Cầu lửa", kind="fire", cd=1.3, speed=190, life=1.4, dmg=3.0, pierce=0,
         count=1, spread=0.0, size=7, recoil=0.35, color=(255, 150, 40), splash=(42, 2.0), mana=MANA_SHOT),
]

SHOT_KEY = pygame.K_l
