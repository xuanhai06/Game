"""Nhận dạng cử chỉ từ 21 điểm mốc bàn tay (tay phải đi, tay trái đánh / hồi)."""
import math

from gesture.config import *


# ---------------------------------------------------------------- NHẬN DẠNG
def _dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def finger_states(points):
    """[trỏ, giữa, áp út, út] -> True nếu ngón duỗi thẳng.
    points: 21 điểm (x, y) theo pixel. Không phụ thuộc hướng bàn tay."""
    wrist = points[0]
    states = []
    for mcp, pip, tip in FINGERS:
        tip_d, pip_d, mcp_d = (_dist(points[tip], wrist), _dist(points[pip], wrist),
                               _dist(points[mcp], wrist))
        states.append(tip_d > pip_d * 0.98 and tip_d > mcp_d * 1.2)
    return states


def point_angle(points):
    """Góc ngón trỏ: 0 = phải, 90 = lên, 180 = trái, -90 = xuống."""
    return math.degrees(math.atan2(-(points[8][1] - points[5][1]),
                                   points[8][0] - points[5][0]))


def hand_angle(points):
    """Hướng bàn tay (từ cổ tay tới gốc ngón giữa): 90 = thẳng đứng, nhỏ hơn 90 = nghiêng sang phải."""
    return math.degrees(math.atan2(-(points[9][1] - points[0][1]),
                                   points[9][0] - points[0][0]))


def move_poses(points):
    """Tay PHẢI (đi): xòe bàn tay rồi xoay nghiêng = đi 'left'/'right'; xòe thẳng đứng = đứng yên;
    nắm tay = 'up' (nhảy). Trả về tập cử chỉ."""
    fs = finger_states(points)
    count = sum(fs)
    if count == 0:                        # nắm tay lại
        return {"up"}
    if count >= 3:                        # xòe tay: xem nghiêng bên nào
        angle = hand_angle(points)
        if -60 <= angle < 90 - TILT_DEG:
            return {"right"}
        if angle > 90 + TILT_DEG or angle <= -120:
            return {"left"}
    return set()


def thumb_move(points):
    poses = move_poses(points)
    for key in ("left", "right", "up"):
        if key in poses:
            return key
    return "none"


def thumb_out(points):
    """Ngón cái chìa ra (xa lòng bàn tay), hướng nào cũng được."""
    palm = _dist(points[0], points[9])
    return _dist(points[4], points[5]) >= 0.55 * palm


def action_pose(points):
    """Tay TRÁI (đánh / chưởng / hồi). Trả về một trong:
    'kick' ngón trỏ (đánh chậm K) | 'punch' ngón cái (đánh nhanh J) | 'shot' trỏ + giữa hoặc cái + giữa (chưởng)
    | 'hp' giữa + áp út + út | 'mp' chỉ ngón út | 'shield' trỏ + út | 'none' (nắm tay, hoặc không khớp)."""
    index, middle, ring, pinky = finger_states(points)
    thumb = thumb_out(points)
    if not (index or middle or ring or pinky):
        return "punch" if thumb else "none"
    if index and not (middle or ring or pinky):
        return "kick"                                  # ngón cái chìa hay không đều tính
    if index and middle and not (ring or pinky):
        return "shot"                                  # trỏ + giữa (chữ V) = chưởng, cái chìa hay không đều tính
    if middle and not (index or ring or pinky):
        return "shot" if thumb else "none"             # cái + giữa cũng bắn chưởng
    if middle and ring and pinky and not index:
        return "hp"
    if pinky and not (index or middle or ring):
        return "mp"
    if index and pinky and not (middle or ring):
        return "shield"
    return "none"


def classify(points):
    """Trả về 'left' | 'right' | 'up' | 'fist' | 'peace' | 'open' | 'none'."""
    index, middle, ring, pinky = finger_states(points)
    count = index + middle + ring + pinky
    if count == 0:
        return "fist"
    if index and not (middle or ring or pinky):
        vx = points[8][0] - points[5][0]
        vy = points[8][1] - points[5][1]
        angle = point_angle(points)
        if 55 <= angle <= 125:
            return "up"
        if -60 <= angle < 55:
            return "right"
        if angle > 125 or angle <= -120:
            return "left"
        return "none"       # chỉ thẳng xuống: bỏ qua cho khỏi đi nhầm
    if index and middle and not (ring or pinky):
        return "peace"
    if count >= 3:
        return "open"
    return "none"
