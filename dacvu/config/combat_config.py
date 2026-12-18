"""Chiến đấu: sát thương đòn chém, chí mạng, vũ khí, vệt chém, gai."""

import pygame


SPIKE_DMG = 12                     # máu mất mỗi lần bị gai đốt
SPIKE_TICK = 0.5                   # giây giữa hai lần đốt khi còn đứng trên gai
SPIKE_BOUNCE = 0                   # lực bật lên mỗi lần bị đốt (0 = không tự bật, ví dụ 190 = bật lên)
SPIKE_NO_JUMP = False              # True: đang đứng trên gai thì không nhảy ra được (chỉ đi ngang)

# Hai đòn chém: J = chém nhanh, sát thương ít | K = chém chậm, sát thương cao, tầm xa hơn
PUNCH_DMG, KICK_DMG = 1, 4         # sát thương mỗi nhát (nhân với sức mạnh nhân vật)

PUNCH_TIME, KICK_TIME = 0.22, 0.70 # thời gian cả cú đánh (giây): càng nhỏ càng nhanh
CRIT_CHANCE = 0.15                 # tỉ lệ chí mạng mỗi đòn trúng (0.15 = 15%), áp dụng cả chém lẫn chưởng
CRIT_MULT = 2.0                    # chí mạng gây sát thương gấp mấy lần

# Vũ khí cận chiến: chỉ hiện khi đang đánh, thay cho cú đấm tay. Không đổi vũ khí
# giữa màn. Để WEAPON = "" nếu muốn quay lại đấm tay.
WEAPON = ""                        # tên file ảnh trong assets (không có .png)

WEAPON_SCALE = 0.75                # phóng nhỏ/to ảnh vũ khí
WEAPON_GRIP = (4, 27)              # điểm tay cầm trong ảnh gốc (x, y)
WEAPON_TIP = (27, 2)               # mũi vũ khí trong ảnh gốc
WEAPON_REACH = 34                  # tầm chém (pixel) phía trước nhân vật
WEAPON_HAND = (6, 18)              # vị trí tay cầm: (ra trước, cao hơn chân) so với nhân vật
WEAPON_SWING = (105, -45)          # vung từ góc này đến góc kia (độ; 0 = ngang, 90 = lên)

# khoảng giây của cú đánh gây sát thương + tầm đánh (pixel) — khớp lúc vệt chém hiện ra
PUNCH_HIT = (0.07, 0.17, 40)      # (bắt đầu, kết thúc, tầm đánh) của J

KICK_HIT = (0.34, 0.54, 54)       # (bắt đầu, kết thúc, tầm đánh) của K: ra đòn trễ hơn, tầm xa hơn

# Hiệu ứng chém (không bắt buộc, thiếu file thì bỏ qua). Đặt vào assets:
#   weapon_slash_1.png, weapon_slash_2.png ...   (từng khung)   HOẶC
#   weapon_slash.png                             (một dải khung nằm ngang)
# Dải ảnh mà khung không vuông (rộng khác cao): khai báo ở FRAME_W phía trên,
# ví dụ FRAME_W = {"weapon_slash": 64}.
# Tương tự weapon_hit_*.png / weapon_hit.png: hiệu ứng nổ tại quái khi bị chém trúng.
SLASH_SCALE = 1.0                  # phóng to/nhỏ vệt chém

SLASH_OFFSET = (18, 20)            # tâm vệt chém: (ra trước, cao hơn chân) so với nhân vật
SLASH_FACES_LEFT = False           # đổi True nếu ảnh vệt chém gốc vẽ hướng sang trái
SLASH_TIME = (0.04, 0.26)          # vệt chém chạy trong khoảng giây này của cú đánh
HIT_FPS = 20                       # tốc độ phát hiệu ứng trúng đòn
HIT_SCALE = 1.0
