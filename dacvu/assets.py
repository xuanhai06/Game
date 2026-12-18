"""Nạp ảnh / hoạt ảnh từ thư mục assets và các hàm vẽ sprite dùng chung."""
import pygame

from dacvu.config import *


def find_ui_file(name):
    """Tìm file giao diện (ảnh thẻ màn) trong các thư mục UI_DIRS; không thấy thì trả None."""
    for folder in UI_DIRS:
        path = folder / name
        try:
            if path.is_file():
                return path
        except OSError:
            pass
    return None


# ---------------------------------------------------------------- HÌNH ẢNH
_anim_cache = {}


def anim_frames(key, anim):
    """Khung hình của một động tác. Hỗ trợ 2 kiểu tên file trong assets/:
    từng khung  <key>_<anim>_1.png, <key>_<anim>_2.png ...  (hoặc _01, _02 ...)
    hoặc một dải ngang  <key>_<anim>.png. Không có thì trả về None."""
    name = f"{key}_{anim}"
    if name not in _anim_cache:
        frames = []
        for pad in (1, 2):               # đánh số _1 _2 ... hoặc _01 _02 ...
            while (ASSETS / f"{name}_{len(frames) + 1:0{pad}d}.png").exists():
                frames.append(pygame.image.load(
                    str(ASSETS / f"{name}_{len(frames) + 1:0{pad}d}.png")).convert_alpha())
            if frames:
                break
        strip = ASSETS / f"{name}.png"
        if not frames and strip.exists():
            image = pygame.image.load(str(strip)).convert_alpha()
            height = image.get_height()
            width = FRAME_W.get(name, height)
            frames = [image.subsurface((i * width, 0, width, height)).copy()
                      for i in range(max(1, image.get_width() // width))]
        if not frames and key in SKIN_TINT:          # skin chưa có ảnh riêng: nhuộm màu ninja
            base = anim_frames(PLAYER_ART, anim)
            for image in base or []:
                tinted = image.copy()
                tinted.fill(SKIN_TINT[key] + (255,), special_flags=pygame.BLEND_RGBA_MULT)
                frames.append(tinted)
        _anim_cache[name] = frames or None
    return _anim_cache[name]


_weapon_cache = {}


def weapon_image():
    """Ảnh vũ khí đã phóng theo WEAPON_SCALE, hoặc None nếu thiếu file."""
    if "img" not in _weapon_cache:
        image = None
        path = ASSETS / f"{WEAPON}.png"
        if WEAPON and path.exists():
            image = pygame.image.load(str(path)).convert_alpha()
            size = (max(1, round(image.get_width() * WEAPON_SCALE)),
                    max(1, round(image.get_height() * WEAPON_SCALE)))
            image = pygame.transform.scale(image, size)
        _weapon_cache["img"] = image
    return _weapon_cache["img"]


def has_weapon():
    return weapon_image() is not None


def scaled(image, scale):
    if scale == 1.0:
        return image
    return pygame.transform.scale(image, (max(1, round(image.get_width() * scale)),
                                          max(1, round(image.get_height() * scale))))


_anchor_cache = {}


def sprite_anchor(key, anim="idle"):
    """(giữa thân, đường chân) trong khung ảnh, lấy từ khung đầu tiên của động tác
    `anim` (mặc định idle): để đặt đúng giữa hộp va chạm và chân chạm đất dù ảnh
    chừa lề trống quanh nhân vật."""
    if (key, anim) not in _anchor_cache:
        frames = anim_frames(key, anim)
        if frames:
            box = frames[0].get_bounding_rect()
            _anchor_cache[(key, anim)] = (SPRITE_ANCHOR_X.get(key, box.centerx), box.bottom)
        else:
            _anchor_cache[(key, anim)] = (None, None)
    return _anchor_cache[(key, anim)]


def art_body(key, anim, scale, width_frac, fallback):
    """Kích thước thân (rộng, cao) tính từ phần ảnh có màu của khung đầu tiên."""
    frames = anim_frames(key, anim)
    if not frames:
        return fallback
    box = frames[0].get_bounding_rect()
    return max(8, int(box.w * scale * width_frac)), max(8, int(box.h * scale))


def blit_sprite(canvas, image, key, cx, bottom, flip, scale=1.0, anchor_anim="idle"):
    """Vẽ ảnh sao cho giữa thân nằm tại cx và chân chạm bottom."""
    scale = scale * SPRITE_SCALE.get(key, 1.0)
    anchor, foot = sprite_anchor(key, anchor_anim)
    if anchor is None:
        anchor, foot = image.get_width() // 2, image.get_height()
    anchor, foot = anchor * scale, foot * scale
    if scale != 1.0:
        image = pygame.transform.scale(image, (max(1, int(image.get_width() * scale)),
                                               max(1, int(image.get_height() * scale))))
    if flip:
        image = pygame.transform.flip(image, True, False)
        anchor = image.get_width() - anchor
    canvas.blit(image, (round(cx - anchor), round(bottom - foot)))


def item_icon(key, color, size):
    image = None
    path = ASSETS / f"item_{key}.png"
    if path.exists():
        image = pygame.transform.scale(
            pygame.image.load(str(path)).convert_alpha(), (size, size))
    if image is None:
        image = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.rect(image, color, (size // 4, size // 6, size // 2, size * 2 // 3),
                         border_radius=3)
        pygame.draw.rect(image, (255, 255, 255), (size // 3, size // 10, size // 3,
                                                  size // 5))
    return image


def flashed(image):
    image = image.copy()
    image.fill((110, 110, 110, 0), special_flags=pygame.BLEND_RGB_ADD)
    return image
