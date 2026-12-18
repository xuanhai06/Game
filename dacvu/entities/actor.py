"""Actor (trọng lực, va chạm đất) và hàm vẽ nhân vật."""
import pygame

from dacvu.maps import loader as tm
from dacvu.config import *
from dacvu.assets import *


# ---------------------------------------------------------------- VẬT THỂ
class Actor:
    """Vật thể có trọng lực và va chạm với đất."""

    def __init__(self, box):
        self.rect = pygame.Rect(box)
        self.fx, self.fy = float(self.rect.x), float(self.rect.y)
        self.vy = 0.0
        self.kvx = 0.0          # lực đẩy lùi
        self.facing = 1
        self.on_ground = False
        self.flash = 0.0
        self.t = 0.0

    def unstick(self, solids):
        for _ in range(48):
            if self.rect.collidelist(solids) == -1:
                break
            self.rect.y -= 1
        self.fx, self.fy = float(self.rect.x), float(self.rect.y)

    def _axis(self, dx, dy, solids):
        hit = False
        if dx:
            self.fx += dx
            self.rect.x = round(self.fx)
            for i in self.rect.collidelistall(solids):
                if self.rect.colliderect(solids[i]):
                    if dx > 0:
                        self.rect.right = solids[i].left
                    else:
                        self.rect.left = solids[i].right
                    self.fx = float(self.rect.x)
                    hit = True
        if dy:
            self.fy += dy
            self.rect.y = round(self.fy)
            for i in self.rect.collidelistall(solids):
                if self.rect.colliderect(solids[i]):
                    if dy > 0:
                        self.rect.bottom = solids[i].top
                    else:
                        self.rect.top = solids[i].bottom
                    self.fy = float(self.rect.y)
                    self.vy = 0.0
                    hit = True
        return hit

    def step(self, vx, dt, solids, width):
        """Đi ngang và rơi. Trả về True nếu đụng tường."""
        self.t += dt
        self.flash = max(0.0, self.flash - dt)
        self.kvx *= max(0.0, 1 - 6 * dt)
        self.vy = min(self.vy + tm.GRAVITY * dt, 520)
        wall = self._axis((vx + self.kvx) * dt, 0, solids)
        self._axis(0, self.vy * dt, solids)
        if self.rect.left < 0:
            self.rect.left = 0
            self.fx = 0.0
        if self.rect.right > width:
            self.rect.right = width
            self.fx = float(self.rect.x)
        self.on_ground = (self.vy >= 0
                          and self.rect.move(0, 1).collidelist(solids) != -1)
        return wall


def player_art(p):
    """Khóa bộ ảnh của người chơi: PLAYER_ART nếu có ảnh, không thì agent1..3."""
    art = SKIN_ART[p.char] if 0 <= p.char < len(SKIN_ART) else PLAYER_ART
    if art and anim_frames(art, "idle"):
        return art
    if PLAYER_ART and anim_frames(PLAYER_ART, "idle"):
        return PLAYER_ART
    return f"agent{p.char + 1}"


def draw_actor(canvas, actor, cam, key, anim, sprite, color, alpha=255, progress=None):
    """Vẽ nhân vật: ảnh trong assets/ nếu có, không thì hình lấy từ map, không
    nữa thì khối màu."""
    rest = getattr(actor, "anchor_anim", "idle")      # động tác "đứng yên" của quái này
    frames = anim_frames(key, anim) or anim_frames(key, rest) or anim_frames(key, "idle")
    image = None
    if frames:
        if progress is not None:   # đòn đánh, chết: phát theo tiến độ 0..1
            image = frames[min(int(progress * len(frames)), len(frames) - 1)]
        else:
            image = frames[int(actor.t * FPS_ANIM) % len(frames)]
    elif sprite is not None:
        image = sprite
    if image is not None:
        flip = (actor.facing < 0) != getattr(actor, "art_left", ART_FACES_LEFT)
        if actor.flash > 0:
            image = flashed(image)
        elif getattr(actor, "tint", None):             # quái tinh anh: nhuộm màu
            image = image.copy()
            image.fill(actor.tint + (255,), special_flags=pygame.BLEND_RGBA_MULT)
        if alpha < 255:
            image = image.copy()
            image.set_alpha(alpha)
        if frames:
            blit_sprite(canvas, image, key, actor.rect.centerx - cam[0],
                        actor.rect.bottom - cam[1], flip, getattr(actor, "scale", 1.0), rest)
        else:   # hình cắt từ map: giữ cách vẽ cũ
            if flip:
                image = pygame.transform.flip(image, True, False)
            canvas.blit(image, image.get_rect(
                midbottom=(actor.rect.centerx - cam[0], actor.rect.bottom - cam[1])))
    else:
        body = actor.rect.move(-cam[0], -cam[1])
        shade = (255, 255, 255) if actor.flash > 0 else color
        pygame.draw.rect(canvas, shade, body)
        pygame.draw.rect(canvas, (255, 255, 255), body, 1)
        eye = body.centerx + actor.facing * body.w // 4
        pygame.draw.rect(canvas, (20, 20, 20), (eye - 1, body.top + 4, 3, 3))
