"""Vật phẩm, nâng cấp trong cửa hàng và bảng vật phẩm quái rơi."""

import pygame


# key, tên, mô tả, giá, màu hình tạm
ITEMS = [
    ("hp_s", "Bình máu nhỏ", "Hồi 30 HP", 20, (220, 60, 60)),
    ("hp_b", "Bình máu lớn", "Hồi 80 HP", 50, (190, 30, 90)),
    ("speed", "Thuốc tốc độ", "Chạy nhanh hơn trong 15 giây", 40, (70, 200, 90)),
    ("power", "Thuốc sức mạnh", "Đánh mạnh gấp rưỡi trong 15 giây", 60, (235, 140, 40)),
    ("shield", "Giáp", "Chặn 1 lần sát thương, hồi 30 giáp", 80, (70, 150, 235)),
    ("food", "Thức ăn", "Hồi 10 HP và 40 MP", 5, (200, 170, 100)),
]

# ---- nâng cấp (tab "Nâng cấp" trong cửa hàng). Giá mỗi cấp = UPGRADE_BASE + UPGRADE_STEP * cấp hiện tại
UPGRADE_BASE = 1000                # giá lần nâng đầu tiên (xu)

UPGRADE_STEP = 200                 # mỗi lần nâng giá tăng thêm (1000 -> 1200 -> 1400 ...)
UPGRADE_MAX = 5                    # số cấp tối đa của mỗi loại
UPGRADE_HP = 20                    # +máu tối đa mỗi cấp
UPGRADE_DMG = 0.10                 # +sát thương mỗi cấp (0.10 = +10%)
UPGRADE_CD = 0.08                  # -thời gian hồi chưởng mỗi cấp (0.08 = nhanh hơn 8%)
UPGRADE_BAG = 1                    # +sức chứa mỗi loại vật phẩm mỗi cấp
UPGRADE_MANA = 20                  # +mana tối đa (thanh năng lượng) mỗi cấp
UPGRADE_ARMOR = 20                 # +độ bền giáp tối đa mỗi cấp nâng (100 -> 120 -> 140 ...)

UPGRADES = [                       # (khóa, tên, biểu tượng dùng ảnh item_<khóa>.png, màu)
    ("hp", "HP tối đa", "hp_s", (220, 60, 60)),
    ("mana", "MP tối đa", "food", (70, 140, 255)),
    ("def", "Độ bền giáp", "shield", (225, 180, 70)),
    ("dmg", "Sát thương", "power", (235, 140, 40)),
    ("cd", "Hồi chưởng nhanh hơn", "speed", (70, 200, 90)),
    ("bag", "Sức chứa vật phẩm", "bag", (200, 170, 100)),
]

# ---- vật phẩm rơi khi hạ quái
DROP_CHANCE = 0.20                 # xác suất quái thường rơi 1 vật phẩm (0.20 = 20%)

DROP_CHANCE_LOW_HP = 0.35          # khi người chơi dưới 40% máu: dễ rơi hơn
DROP_PITY = 7                      # hạ liên tiếp chừng này quái mà chưa rơi gì thì con kế chắc chắn rơi
DROP_LIFE = 14.0                   # giây vật phẩm nằm trên đất trước khi biến mất (chớp 3 giây cuối)
DROP_WEIGHTS = {"food": 30, "hp_s": 30, "speed": 14, "power": 14, "hp_b": 7, "shield": 5}
BOSS_DROPS = ("hp_b", "shield")    # boss chắc chắn rơi những món này (cộng 1 món ngẫu nhiên)
