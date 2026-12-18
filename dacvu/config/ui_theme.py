"""Màu sắc giao diện vàng, tên game ở menu, thời gian chuyển cảnh, chữ hội thoại."""

import pygame


MENU_BG = "background.tmx"        # map Tiled làm hình nền menu (thiếu file thì dùng nền màu)
MENU_TITLE = "ĐẶC VỤ BÓNG ĐÊM"
MENU_SUB = ""        # dòng phụ dưới tên game ở menu (để trống = không hiện)

# ---------------------------------------------------------------- GIAO DIỆN VÀNG (menu, thoại, chuyển cảnh)
UI_GOLD, UI_GOLD_LIGHT, UI_GOLD_DARK = (232, 178, 64), (255, 214, 110), (118, 80, 28)

UI_NAVY, UI_NAVY_SEL = (30, 38, 54), (78, 56, 26)      # nền khung thường / khung đang chọn
UI_TITLE = (255, 204, 72)                              # chữ vàng tiêu đề (có viền nâu)
UI_CREAM, UI_CREAM_DIM = (240, 232, 208), (205, 198, 178)
UI_OUTLINE = (40, 22, 8)
FADE_OUT, FADE_IN = 0.28, 0.40       # giây mờ ra đen / mờ vào khi chuyển cảnh
NPC_TYPE_SPEED = 48                  # chữ/giây khi lời thoại hiện dần
NPC_PORTRAIT_CROP = 0.62             # chân dung lấy phần trên của NPC (0.62 = đầu và thân trên)
