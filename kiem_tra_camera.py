"""Chạy file này để biết vì sao camera không lên:  python kiem_tra_camera.py
Nó thử từng bước và in ra bước nào hỏng."""
import os
import sys
print("Python:", sys.version.split()[0], "|", sys.executable)
try:
    import cv2
    print("1. opencv OK", cv2.__version__)
except Exception as e:
    sys.exit(f"1. LỖI opencv: {e}\n   -> chạy: python -m pip install opencv-python")
try:
    import mediapipe
    print("2. mediapipe OK", mediapipe.__version__)
except Exception as e:
    sys.exit(f"2. LỖI mediapipe: {e}\n   -> chạy: python -m pip install mediapipe")
found = False
backends = [cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_ANY] if os.name == "nt" else [cv2.CAP_ANY]
for index in range(4):
    for b in backends:
        cap = cv2.VideoCapture(index, b)
        ok = cap.isOpened() and cap.read()[0]
        cap.release()
        print(f"3. camera {index} backend {b}: {'MỞ ĐƯỢC' if ok else 'không'}")
        found = found or ok
        if ok:
            break
if not found:
    sys.exit("   -> Không camera nào mở được: đóng Zoom/Meet/Camera, bật quyền camera cho app desktop")
here = os.path.dirname(os.path.abspath(__file__))
model = os.path.join(here, "hand_landmarker.task")
print("4. model tay:", "CÓ" if os.path.exists(model) else "CHƯA CÓ (game sẽ tự tải, cần mạng)")
print("Mọi thứ ổn. Chạy: python game.py")
