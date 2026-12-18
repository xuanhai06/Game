"""Số chỉnh điều khiển cử chỉ: độ nhạy, thời gian hồi, đường dẫn model."""
import os
from pathlib import Path


HERE = Path(__file__).resolve().parents[1]
MODEL_PATH = HERE / "hand_landmarker.task"
MODEL_URL = ("https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
             "hand_landmarker/float16/1/hand_landmarker.task")
CAM_INDEX = int(os.environ.get("CAM_INDEX", "0"))   # camera thứ mấy (0 = mặc định)
FRAME_W, FRAME_H = 640, 480
PREVIEW_W, PREVIEW_H = 280, 210
STABLE_FRAMES = 1        # một cử chỉ phải giữ ổn định mấy khung mới tính
RELEASE_FRAMES = 5       # mất cử chỉ mấy khung mới coi là đã bỏ tay (đi/nhảy mượt hơn)
ATTACK_COOLDOWN = 0.30   # giây giữa 2 lần đánh bằng cử chỉ
HOLD_REPEAT = 0.05       # giữ ngón trỏ / ngón cái / chữ V: cứ bấy nhiêu giây thử đánh (bắn) tiếp (game tự chờ cú trước / hồi chiêu)
ITEM_COOLDOWN = 1.0      # giây giữa 2 lần dùng vật phẩm hồi (HP / MP / giáp) bằng cử chỉ
ACTION_STABLE_FRAMES = 3 # cử chỉ tay trái phải giữ ổn định mấy khung mới tính (tránh nhầm lúc đang đổi ngón)
TILT_DEG = 25            # tay phải nghiêng quá bấy nhiêu độ so với thẳng đứng thì mới đi (nhỏ = nhạy hơn)
SHOT_COOLDOWN = 0.60     # giây giữa 2 lần bắn chưởng bằng cử chỉ (game còn tính thêm hồi chiêu và MP)
SWAP_HANDS = os.environ.get("SWAP_HANDS") == "1"   # đặt 1 nếu máy nhận ngược tay trái/phải (hoặc bấm H trong game)
WINDOW = "Camera dieu khien (khong tat cua so nay khi dang choi)"
# Khung camera nằm ở CỬA SỔ RIÊNG bên ngoài game (vẽ bằng luồng chính của game cho ổn định).
# Đóng cửa sổ đó thì khung camera hiện lại trong game. Muốn luôn ở trong game: set CAM_WINDOW=0
SHOW_CV_WINDOW = os.environ.get("CAM_WINDOW", "1") != "0"
SHOW_NUMBERS = os.environ.get("LANDMARK_NUM") == "1"   # hiện số thứ tự 0-20 cạnh mỗi điểm
LOST_HAND_SECONDS = 0.3  # mất tay quá lâu thì đứng yên
# điểm mốc bàn tay của MediaPipe: 0 cổ tay; 5,9,13,17 gốc 4 ngón;
# 6,10,14,18 khớp giữa; 8,12,16,20 đầu ngón
FINGERS = ((5, 6, 8), (9, 10, 12), (13, 14, 16), (17, 18, 20))
HAND_LINES = ((0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8),
              (5, 9), (9, 10), (10, 11), (11, 12), (9, 13), (13, 14), (14, 15),
              (15, 16), (13, 17), (17, 18), (18, 19), (19, 20), (0, 17))
POSE_NAMES = {"left": "đi trái", "right": "đi phải", "up": "nhảy",
              "punch": "đánh nhanh J", "kick": "đánh chậm K", "shot": "bắn chưởng",
              "hp": "hồi HP", "mp": "hồi MP", "shield": "hồi giáp", "none": "-"}
