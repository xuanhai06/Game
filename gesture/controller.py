"""Luồng camera + MediaPipe và GestureController (game gọi poll() mỗi khung hình)."""
import math
import os
import threading
import time
import urllib.request
from pathlib import Path

from gesture.config import *
from gesture.poses import *


class State:
    """Kết quả mỗi lần poll(): move -1/0/1, jump, punch (J), kick (K), shot (L), heal_hp/mp/shield, pose."""

    def __init__(self):
        self.move = 0
        self.jump = False
        self.punch = False
        self.kick = False
        self.shot = False
        self.heal_hp = False
        self.heal_mp = False
        self.heal_shield = False
        self.pose = "none"


# ---------------------------------------------------------------- CAMERA
class GestureController:
    def __init__(self):
        self.enabled = True
        self.swap = SWAP_HANDS             # True: đổi vai hai tay (tay trái đi, tay phải đánh); phím H trong game
        self.status = "Đang khởi động camera..."
        self.ok = False                    # True khi camera + model đã chạy
        self._stop = False
        self._lock = threading.Lock()
        self._flags = {k: False for k in ("left", "right", "up", "punch", "kick", "shot", "hp", "mp", "shield")}
        self._events = []
        self._poses = ["none"]
        self._preview = None
        self._big = None                 # ảnh cho cửa sổ camera riêng
        self.window = SHOW_CV_WINDOW     # True: đang dùng cửa sổ riêng
        self._shown = 0
        self._last_attack = 0.0
        self._last_shot = 0.0
        self._last_item = 0.0
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    # ---- phía game
    def poll(self):
        state = State()
        with self._lock:
            flags = dict(self._flags)
            events, self._events = self._events, []
            state.pose = self._poses[0] if self._poses else "none"
        state.move = (1 if flags["right"] else 0) - (1 if flags["left"] else 0)
        state.jump = flags["up"]
        state.punch = "punch" in events
        state.kick = "kick" in events
        state.shot = "shot" in events
        state.heal_hp = "hp" in events
        state.heal_mp = "mp" in events
        state.heal_shield = "shield" in events
        return state

    def preview(self):
        """(bytes RGB, (w, h)) của ảnh camera nhỏ có vẽ khung xương tay, hoặc None."""
        with self._lock:
            return self._preview

    def show_window(self):
        """Gọi MỖI KHUNG từ luồng chính của game: hiện/cập nhật cửa sổ camera riêng."""
        if not self.window or not self.ok:
            return
        with self._lock:
            big = self._big
        if big is None:
            return
        try:
            import cv2
            cv2.imshow(WINDOW, big)
            cv2.waitKey(1)
            self._shown += 1
            if self._shown == 1:             # lần đầu: đưa cửa sổ camera ra mép phải màn hình
                try:
                    if os.name == "nt":
                        import ctypes
                        screen_w = ctypes.windll.user32.GetSystemMetrics(0)
                        cv2.moveWindow(WINDOW, max(0, screen_w - 380), 40)
                except Exception:
                    pass
            if self._shown > 30 and cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
                self.window = False          # cậu đóng cửa sổ camera: quay về hiện trong game
        except Exception:
            self.window = False              # máy không hiện được cửa sổ riêng: hiện trong game

    def stop(self):
        self._stop = True
        self._thread.join(timeout=1.5)
        try:
            import cv2
            cv2.destroyAllWindows()
        except Exception:
            pass

    # ---- phía camera (chạy trong luồng riêng để game không bị giật)
    def _set_status(self, text):
        self.status = text
        print("[camera]", text, flush=True)

    def _ensure_model(self):
        if MODEL_PATH.exists() and MODEL_PATH.stat().st_size > 1_000_000:
            return True
        self._set_status("Đang tải model nhận diện tay (chỉ lần đầu)...")
        part = MODEL_PATH.with_suffix(".part")
        try:
            urllib.request.urlretrieve(MODEL_URL, part)
            part.replace(MODEL_PATH)
            return True
        except Exception as error:   # mất mạng, bị chặn...
            self._set_status("Không tải được model tay. Tải tay file từ " + MODEL_URL
                             + " rồi để cạnh game.py (" + type(error).__name__ + ")")
            return False

    def _run(self):
        try:
            self._run_inner()
        except Exception as error:      # mọi lỗi đều hiện ra, không im lặng
            import traceback
            traceback.print_exc()
            self._set_status("Lỗi camera: " + type(error).__name__ + ": " + str(error)[:70])

    def _run_inner(self):
        try:
            import cv2
        except Exception as error:
            self._set_status("Thiếu opencv (" + str(error)[:50] + "). Chạy: pip install opencv-python")
            return
        # mở camera TRƯỚC để đèn camera sáng, rồi mới lo model
        cap = None
        backends = ([cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_ANY] if os.name == "nt"
                    else [cv2.CAP_ANY])
        for index in dict.fromkeys([CAM_INDEX, 0, 1, 2]):
            for backend in backends:
                trial = cv2.VideoCapture(index, backend)
                if trial.isOpened() and trial.read()[0]:
                    cap = trial
                    break
                trial.release()
            if cap:
                break
        if cap is None:
            self._set_status("Không mở được camera nào (đóng Zoom/Meet/app Camera; "
                             "Windows: Settings > Privacy > Camera > cho phép app desktop)")
            return
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_W)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_H)
        self._set_status("Đã mở camera, đang nạp thư viện nhận diện tay...")
        try:
            import mediapipe as mp
        except Exception as error:
            cap.release()
            self._set_status("Thiếu mediapipe (" + str(error)[:50] + "). Chạy: pip install mediapipe")
            return
        if not self._ensure_model():
            cap.release()
            return
        try:
            options = mp.tasks.vision.HandLandmarkerOptions(
                # đọc file vào bộ nhớ: MediaPipe không mở được file nếu đường dẫn có chữ
                # có dấu (ví dụ thư mục "Sao chép"), nhưng nạp từ bộ nhớ thì không sao
                base_options=mp.tasks.BaseOptions(
                    model_asset_buffer=MODEL_PATH.read_bytes()),
                running_mode=mp.tasks.vision.RunningMode.VIDEO,
                num_hands=2,
                min_hand_detection_confidence=0.3,
                min_hand_presence_confidence=0.3,
                min_tracking_confidence=0.3)
            detector = mp.tasks.vision.HandLandmarker.create_from_options(options)
        except Exception as error:
            cap.release()
            self._set_status("Lỗi nạp model tay: " + str(error)[:80])
            return

        self.ok = True
        self._set_status("Camera đang chạy")

        hold = {k: 0 for k in self._flags}        # số khung liên tiếp có cử chỉ
        gone = {k: 0 for k in self._flags}        # số khung liên tiếp không có
        active = {k: False for k in self._flags}
        last_seen = time.time()
        start = time.time()
        last_ts = -1
        single_role = ["move"]
        fps, fps_last = 0.0, time.time()      # FPS của camera (làm mượt)
        try:
            while not self._stop:
                got, frame = cap.read()
                if not got:
                    time.sleep(0.01)
                    continue
                frame = cv2.flip(frame, 1)                 # lật như gương
                height, width = frame.shape[:2]
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                ts = max(int((time.time() - start) * 1000), last_ts + 1)
                last_ts = ts
                result = detector.detect_for_video(
                    mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), ts)

                poses, seen, hands = [], set(), []
                for n, hand in enumerate(result.hand_landmarks or []):
                    points = [(p.x * width, p.y * height) for p in hand]
                    try:
                        side = result.handedness[n][0].category_name   # "Left" / "Right"
                    except Exception:
                        side = "Right"
                    hands.append((points, side))
                    for a, b in HAND_LINES:
                        cv2.line(frame, tuple(map(int, points[a])),
                                 tuple(map(int, points[b])), (0, 255, 120), 2)
                    # vẽ đủ 21 điểm mốc (đầu ngón to hơn); đặt LANDMARK_NUM=1 để hiện thêm số 0-20
                    for i, pt in enumerate(points):
                        center = (int(pt[0]), int(pt[1]))
                        tip = i in (4, 8, 12, 16, 20)
                        cv2.circle(frame, center, 6 if tip else 4, (0, 0, 255), -1)
                        cv2.circle(frame, center, 6 if tip else 4, (255, 255, 255), 1)
                        if SHOW_NUMBERS:
                            cv2.putText(frame, str(i), (center[0] + 5, center[1] - 5),
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
                # nửa trái khung hình = tay đánh/hồi, nửa phải = tay đi (theo vị trí, có đệm giữa để khỏi nhảy vai)
                if len(hands) >= 2:
                    order = sorted(range(len(hands)), key=lambda i: hands[i][0][0][0])
                    roles = {order[0]: "act"}
                    for i in order[1:]:
                        roles[i] = "move"
                else:
                    x = hands[0][0][0][0] / width if hands else 0.5
                    if x < 0.42:
                        single_role[0] = "act"
                    elif x > 0.58:
                        single_role[0] = "move"
                    roles = {0: single_role[0]}
                if self.swap:                       # phím H trong game: đổi vai hai tay
                    roles = {i: ("act" if r == "move" else "move") for i, r in roles.items()}
                for n, (points, _) in enumerate(hands):
                    role = roles[n]
                    if role == "move":
                        found = move_poses(points)
                        shown = "+".join(sorted(found)) or "none"
                    else:
                        found = {action_pose(points)} - {"none"}
                        shown = action_pose(points)
                    poses.append((role, shown))
                    seen |= found
                if poses:
                    last_seen = time.time()
                elif time.time() - last_seen > LOST_HAND_SECONDS:
                    seen = set()

                now = time.time()
                events = []
                for key in self._flags:
                    if key in seen:
                        hold[key] += 1
                        gone[key] = 0
                    else:
                        hold[key] = 0
                        gone[key] += 1
                    was = active[key]
                    need = STABLE_FRAMES if key in ("left", "right", "up") else ACTION_STABLE_FRAMES
                    if not was and hold[key] >= need:
                        active[key] = True
                        if key in ("punch", "kick") and now - self._last_attack > ATTACK_COOLDOWN:
                            self._last_attack = now
                            events.append(key)
                        elif key == "shot" and now - self._last_shot > SHOT_COOLDOWN:
                            self._last_shot = now
                            events.append("shot")
                        elif key in ("hp", "mp", "shield") and now - self._last_item > ITEM_COOLDOWN:
                            self._last_item = now
                            events.append(key)
                    elif was and gone[key] >= RELEASE_FRAMES:
                        active[key] = False
                    elif was and key in ("punch", "kick") and now - self._last_attack > HOLD_REPEAT:
                        self._last_attack = now           # giữ nguyên cử chỉ = đánh liên tục
                        events.append(key)                # (game bỏ qua nếu cú trước chưa xong)
                    elif was and key == "shot" and now - self._last_shot > HOLD_REPEAT:
                        self._last_shot = now             # giữ nguyên cử chỉ = bắn chưởng liên tục
                        events.append("shot")             # (game tự chờ hồi chiêu và trừ MP)
                # đi trái và phải không thể cùng lúc
                if active["left"] and active["right"]:
                    active["left"] = active["right"] = False
                if "left" in seen and "right" not in seen:
                    active["right"] = False
                elif "right" in seen and "left" not in seen:
                    active["left"] = False

                label = (" | ".join(("PHẢI " if r == "move" else "TRÁI ")
                                    + POSE_NAMES.get(p, "-") for r, p in poses)
                         if poses else "không thấy tay")
                small = cv2.resize(frame, (PREVIEW_W, PREVIEW_H))
                cv2.putText(small, " ".join(("R:" if r == "move" else "L:") + p
                                            for r, p in poses) or "no hand",
                            (6, PREVIEW_H - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                            (0, 255, 255), 1)
                tick = time.time()
                inst = 1.0 / max(tick - fps_last, 1e-3)
                fps_last = tick
                fps = inst if fps == 0 else fps * 0.9 + inst * 0.1
                fps_text = "FPS %d" % round(fps)
                cv2.putText(small, fps_text, (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                            (0, 0, 0), 3)
                cv2.putText(small, fps_text, (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                            (0, 255, 0), 1)
                small = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
                big = None
                if self.window:        # ảnh cho cửa sổ camera riêng (game vẽ ở luồng chính)
                    big = cv2.resize(frame, (360, 270))
                    cv2.putText(big, " ".join(("R:" if r == "move" else "L:") + p
                                              for r, p in poses) or "no hand",
                                (6, 262), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
                    cv2.putText(big, fps_text, (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55,
                                (0, 0, 0), 3)
                    cv2.putText(big, fps_text, (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55,
                                (0, 255, 0), 1)
                with self._lock:
                    self._flags = dict(active)
                    self._events.extend(events)
                    self._poses = [label]
                    self._preview = (small.tobytes(), (PREVIEW_W, PREVIEW_H))
                    self._big = big
        finally:
            cap.release()
            try:
                detector.close()
            except Exception:
                pass
