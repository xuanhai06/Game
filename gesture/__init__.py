"""Điều khiển game bằng cử chỉ tay qua camera (OpenCV + MediaPipe).

Cài đặt:  pip install opencv-python mediapipe
Lần chạy đầu game tự tải model nhận diện tay (~8 MB) về thư mục game
(file hand_landmarker.task). Cần có mạng đúng một lần.

CỬ CHỈ  (camera lật như gương: tay trái của cậu nằm bên trái khung hình)
  TAY PHẢI = DI CHUYỂN    xòe cả bàn tay rồi XOAY nghiêng sang bên nào thì đi bên đó
      xòe thẳng đứng = đứng yên | NẮM TAY lại = nhảy
  TAY TRÁI = ĐÁNH / CHƯỞNG / HỒI
      giơ NGÓN TRỎ = đánh chậm (phím K) | giơ NGÓN CÁI = đánh nhanh (phím J)  (giữ nguyên = đánh / bắn liên tục)
      NGÓN TRỎ + NGÓN GIỮA (chữ V) hoặc NGÓN CÁI + NGÓN GIỮA = bắn chưởng (phím L)
      NGÓN GIỮA + ÁP ÚT + ÚT = hồi HP | chỉ NGÓN ÚT = hồi MP | NGÓN TRỎ + ÚT = hồi giáp
      nắm tay = không làm gì
Đặt tay phải (đi) ở nửa phải, tay trái (đánh) ở nửa trái khung hình. Dùng cả 2 tay cùng lúc
để vừa đi vừa đánh. Chỉ 1 tay thì game phân vai theo vị trí tay trong khung hình.
Khi đang ở hội thoại, màn "Thất bại", màn "Qua màn": giơ ngón cái (tay trái) = Enter.

File này chỉ lo phần camera. game.py gọi GestureController.poll() mỗi khung hình.
"""
from gesture.controller import GestureController, State  # noqa: F401
