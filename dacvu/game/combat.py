"""Đánh nhau: trúng đòn, chưởng, combo."""
import math
import random

import pygame

from dacvu.config import *
from dacvu.assets import *
from dacvu.weapon_fx import *
from dacvu.sound import *
from dacvu.maps.tiled_entities import *
from dacvu.input_keys import *
from dacvu.entities import *


class CombatMixin:
    """Đánh nhau: trúng đòn, chưởng, combo."""

    def player_hit(self, e, damage, direction):
        """Người chơi gây sát thương lên quái e (đòn chém hoặc chưởng): hiệu ứng, combo, rung."""
        p = self.player
        crit = random.random() < CRIT_CHANCE          # chí mạng: nhân sát thương
        if crit:
            damage *= CRIT_MULT
        armor = e.cfg.get("armor", 0.0)               # giáp của quái giảm sát thương nhận vào
        if armor:
            damage = max(0.25, damage * (1.0 - armor))
        if not e.take_hit(damage, direction):
            return False
        shown = round(damage, 1)
        if crit:
            for _ in range(2):
                self.sparks(e.rect.centerx, e.rect.centery, (255, 120, 60))
            self.popup(e.rect.centerx, e.rect.top - 8, f"Critical {shown:g}!",
                       (255, 90, 60), 24)
            self.add_shake(3)
            self.hitstop = max(self.hitstop, 0.07)
        self.sparks(e.rect.centerx, e.rect.centery, (160, 200, 255) if armor else (255, 240, 160))
        if not crit:                                  # đòn trúng quái có giáp: số màu xanh nhạt
            self.popup(e.rect.centerx, e.rect.top - 2, f"{shown:g}",
                       (160, 200, 255) if armor else (255, 235, 120), 20 if damage > 1 else 16)
        self.combo += 1
        self.combo_t = 2.2
        self.best_combo = max(self.best_combo, self.combo)
        if self.combo % 5 == 0:          # thưởng vàng mỗi 5 đòn liên tiếp
            self.gold += 2
            self.popup(p.rect.centerx, p.rect.top - 14,
                       f"COMBO x{self.combo}! +2", (255, 150, 60), 20)
        if e.dead:                       # đòn kết liễu mạnh hơn
            self.add_shake(12 if e.is_boss else 4)
            self.hitstop = max(self.hitstop, 0.18 if e.is_boss else 0.08)
        else:
            self.add_shake(2.5 if not e.is_boss else 3.5)
            self.hitstop = max(self.hitstop, 0.045)
        if anim_frames("weapon", "hit"):
            self.hitfx.append([e.rect.centerx, e.rect.centery, 0.0])
        return True

    def fire_shot(self):
        """Bắn chưởng theo nhân vật đang chơi (phím L)."""
        p = self.player
        if self.mode != "play" or p.hp <= 0 or p.shot_cd > 0:
            return
        spec = shot_spec(p.char)
        cost = spec.get("mana", 10)
        if p.mana < cost:                                  # hết mana: không bắn được
            p.mana_warn = 0.6
            p.shot_cd = 0.25
            self.popup(p.rect.centerx, p.rect.top - 6, "Hết MP! Ăn thức ăn (phím 6)",
                       (120, 170, 255), 14)
            return
        p.mana -= cost
        self.auto_face()
        p.shot_cd, p.cast_t = spec["cd"] * self.cd_mult(), spec["recoil"]
        self.sfx.play("shot")
        x = p.rect.centerx + p.facing * (p.rect.w // 2 + 6)
        y = p.rect.top + PH * 0.42
        n = spec["count"]
        for i in range(n):
            ang = (i - (n - 1) / 2) * spec["spread"]
            vx = p.facing * spec["speed"] * math.cos(ang)
            vy = spec["speed"] * math.sin(ang)
            self.shots.append(PlayerShot(x, y, vx, vy, spec, spec["dmg"] * p.power, p.facing))
        for _ in range(5):               # tia lửa ở tay lúc phóng
            self.particles.append([x, y, p.facing * random.uniform(20, 90),
                                   random.uniform(-70, 10), 0.25, spec["color"]])

    def boom(self, shot, x, y):
        """Cầu lửa nổ: gây sát thương lan quanh điểm nổ."""
        radius, dmg = shot.spec["splash"]
        self.rings.append([x, y, 0.0, shot.spec["color"], radius])
        self.add_shake(3)
        for _ in range(14):
            self.particles.append([x, y, random.uniform(-120, 120), random.uniform(-150, -10),
                                   0.45, random.choice(((255, 90, 30), (255, 190, 60),
                                                        (255, 240, 150)))])
        area = pygame.Rect(0, 0, radius * 2, radius * 2)
        area.center = (int(x), int(y))
        for e in self.enemies:
            if id(e) not in shot.hit and not e.dead and area.colliderect(e.rect):
                shot.hit.add(id(e))
                self.player_hit(e, dmg * self.player.power, shot.facing)

    def update_shots(self, dt):
        for ring in list(self.rings):
            ring[2] += dt
            if ring[2] > 0.3:
                self.rings.remove(ring)
        for sh in list(self.shots):
            sh.x += sh.vx * dt
            sh.y += sh.vy * dt
            sh.age += dt
            sh.life -= dt
            kind = sh.spec["kind"]
            if kind == "fire" and random.random() < 0.7:     # vệt lửa phía sau
                self.particles.append([sh.x - sh.facing * 5, sh.y + random.uniform(-3, 3),
                                       -sh.facing * random.uniform(10, 40),
                                       random.uniform(-40, 0), 0.25,
                                       random.choice(((255, 120, 30), (255, 200, 80)))])
            elif kind == "wave" and random.random() < 0.5:
                self.particles.append([sh.x - sh.facing * 6, sh.y + random.uniform(-9, 9),
                                       0, random.uniform(-20, 0), 0.3, (150, 225, 255)])
            hit_wall = (sh.rect.collidelist(self.solids) != -1
                        or not 0 <= sh.x <= self.width)
            gone = sh.life <= 0 or hit_wall
            if not gone:
                for e in self.enemies:
                    if id(e) in sh.hit or e.dead or not sh.rect.colliderect(e.rect):
                        continue
                    sh.hit.add(id(e))
                    self.player_hit(e, sh.dmg, sh.facing)
                    if sh.left <= 0:
                        gone = True
                        break
                    sh.left -= 1
            if gone:
                self.shots.remove(sh)
                if kind == "fire" and (hit_wall or sh.hit or sh.life <= 0):
                    self.boom(sh, sh.x, sh.y)
                elif kind != "wave":
                    self.sparks(sh.x, sh.y, sh.spec["color"])

    def draw_shots(self, canvas, cam):
        cx, cy = cam[0], cam[1]
        for ring in self.rings:
            t = ring[2] / 0.3
            r = int(ring[4] * (0.3 + 0.7 * t))
            pygame.draw.circle(canvas, ring[3], (int(ring[0]) - cx, int(ring[1]) - cy), r,
                               max(1, int(4 * (1 - t))))
        for sh in self.shots:
            x, y = int(sh.x) - cx, int(sh.y) - cy
            kind, size = sh.spec["kind"], sh.spec["size"]
            if kind == "star":                       # phi tiêu xoay tròn
                ang = sh.age * 22 * sh.facing
                pts = []
                for i in range(8):
                    r = size + 2 if i % 2 == 0 else size * 0.45
                    a = ang + i * math.pi / 4
                    pts.append((x + r * math.cos(a), y + r * math.sin(a)))
                pygame.draw.polygon(canvas, (40, 45, 60), [(px + 1, py + 1) for px, py in pts])
                pygame.draw.polygon(canvas, sh.spec["color"], pts)
                pygame.draw.circle(canvas, (60, 70, 90), (x, y), 1)
            elif kind == "wave":                     # kiếm khí hình lưỡi liềm, xuyên quái
                image = shot_image("wave", size)
                if sh.facing > 0:               # ảnh vẽ sẵn cong về bên trái nên lật khi bay sang phải
                    image = pygame.transform.flip(image, True, False)
                canvas.blit(image, image.get_rect(center=(x, y)))
            else:                                    # cầu lửa nhấp nháy
                flick = int(math.sin(sh.age * 40) * 1.5)
                pygame.draw.circle(canvas, (200, 50, 20), (x, y), size + 3 + flick)
                pygame.draw.circle(canvas, (255, 140, 40), (x, y), size + flick)
                pygame.draw.circle(canvas, (255, 235, 150), (x, y), max(2, size // 2))

    def player_attack(self, kind):
        """Bắt đầu cú chém và kêu đúng lúc (chỉ khi cú trước đã xong, khỏi kêu liên tục)."""
        p = self.player
        if p.atk is None and p.hp > 0:
            self.sfx.play("slash")
        p.start_attack(kind)

    def auto_face(self, keys=None):
        """Đứng yên mà bấm đánh: tự quay về phía quái gần nhất (kể cả quái ở sau lưng)."""
        p = self.player
        if p.atk is not None:
            return                                       # đang trong cú đánh thì không quay
        keys = keys if keys is not None else pygame.key.get_pressed()
        if (keys[pygame.K_a] or keys[pygame.K_LEFT] or keys[pygame.K_d] or keys[pygame.K_RIGHT]):
            return                                       # đang bấm hướng thì nghe theo người chơi
        nearest = None
        for e in self.enemies:
            if getattr(e, "dead", False):
                continue
            dx = e.rect.centerx - p.rect.centerx
            if abs(dx) <= AUTO_FACE_RANGE and abs(e.rect.centery - p.rect.centery) <= AUTO_FACE_DY:
                if nearest is None or abs(dx) < abs(nearest):
                    nearest = dx
        if nearest is not None and abs(nearest) > 2:
            p.facing = 1 if nearest > 0 else -1
