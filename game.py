"""Đặc vụ bóng đêm - bản chơi thử có nhân vật, quái, boss, NPC, vàng, cửa hàng.

Cài đặt:  pip install pygame-ce pytmx
Chạy:     python game.py            (bắt đầu từ map_1.tmx)
          python game.py map_2.tmx  (vào thẳng map 2)

Cần để cùng thư mục: game.py, thư mục dacvu/ và gesture/, map_1.tmx, map_2.tmx, map_3.tmx
(cùng các file .tsx và ảnh tileset như khi mở bằng Tiled).

PHÍM
  A/D hoặc mũi tên   đi             Space/W/Lên   nhảy
  J   đánh nhanh     K   đánh chậm     L   bắn chưởng (mỗi nhân vật một kiểu)
  E   nói chuyện với NPC
  B   mở cửa hàng    1-6 dùng vật phẩm
  F1/F2/F3 đổi map   F5 chơi lại map   F9 cộng 100 vàng (để thử cửa hàng)
  G   bật/tắt điều khiển bằng camera      Esc về menu (menu: Bắt đầu, Chọn màn, Hướng dẫn, Cài đặt)

CAMERA (xem gesture.py)   pip install opencv-python mediapipe
  python game.py            chạy có camera       python game.py --no-camera   chỉ dùng phím
  Tay phải: xòe bàn tay rồi xoay sang bên nào đi bên đó | xòe thẳng = đứng yên | nắm tay = nhảy
  Tay trái: trỏ = đánh chậm K | cái = đánh nhanh J | trỏ + giữa = chưởng L
            giữa + áp út + út = hồi HP | út = hồi MP | trỏ + út = hồi giáp | nắm tay = không làm gì

LAYER TRONG TILED (hình bạn đặt chỉ để đánh dấu, game tự thay bằng nhân vật động)
  Enemy  quái thường: LOẠI QUÁI được nhận ra theo TILESET của hình
         (Hurt1, Hurt2, Hurt3...). Đổi chỉ số từng loại ở bảng ENEMY_TYPES.
  Boss   boss của map (map 1 -> boss 1, map 2 -> boss 2, map 3 -> boss 3)
  NPC    người hướng dẫn

THAY HÌNH THẬT: bỏ ảnh vào thư mục assets/ với tên  <khóa>_<động tác>.png
  Mỗi ảnh là 1 hàng khung hình xếp ngang; mỗi khung mặc định là hình vuông
  (rộng = cao). Khung không vuông thì ghi vào bảng FRAME_W.
  Nhân vật   ninja_idle, ninja_run, ninja_jump, ninja_punch, ninja_kick,
             ninja_hurt, ninja_death   (dùng chung cho cả 3 nhân vật, xem PLAYER_ART)
  Quái       quai_hurt1_idle, quai_hurt1_walk, quai_hurt1_attack, quai_hurt1_hurt,
             quai_hurt1_death (đổi hurt1 thành tên tileset của loại quái đó)
  Boss       boss1_idle, boss1_walk, boss1_attack, boss1_hurt, boss1_death
  NPC        npc_idle        Vàng  coin_idle
  Vật phẩm   item_hp_s, item_hp_b, item_speed, item_power, item_shield, item_food
Thiếu ảnh nào thì dùng hình tạm cho cái đó.


CẤU TRÚC MÃ NGUỒN (xem CAU_TRUC.md):
  game.py          file chạy (chỉ có hàm main)
  dacvu/config/    mọi con số chỉnh game (cốt truyện, quái, boss, vật phẩm...)
  dacvu/entities/  người chơi, quái, boss, đạn, vật rơi
  dacvu/game/      lớp Game chia theo chức năng (menu, cửa hàng, HUD...)
  dacvu/maps/      nạp map Tiled và hiệu ứng map
  gesture/         điều khiển bằng camera
"""
import sys
from pathlib import Path

from dacvu.config import *
from dacvu.maps import loader as tm
from dacvu.game import Game


def main():
    level = 0
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if args and Path(args[0]).name in tm.MAPS:
        level = tm.MAPS.index(Path(args[0]).name)
    Game(level, use_camera="--no-camera" not in sys.argv, show_menu=not args).run()


if __name__ == "__main__":
    main()
