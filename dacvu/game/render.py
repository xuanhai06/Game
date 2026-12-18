"""Vẽ cảnh chơi mỗi khung hình."""
import math
import random

import pygame

from dacvu.maps import loader as tm
from dacvu.config import *
from dacvu.assets import *
from dacvu.weapon_fx import *
from dacvu.sound import *
from dacvu.maps.tiled_entities import *
from dacvu.input_keys import *
from dacvu.entities import *


class RenderMixin:
    """Vẽ cảnh chơi mỗi khung hình."""

    def draw(self, dt):
        if self.mode == "menu":
            return self.draw_menu(dt)
        canvas, p = self.canvas, self.player
        view_w, view_h = canvas.get_size()
        cam_x = max(0, min(p.rect.centerx - view_w // 2, self.width - view_w))
        cam_y = max(0, min(p.rect.centery - view_h // 2, self.height - view_h))
        cam = self.cam = (cam_x, cam_y)

        canvas.fill((0, 0, 0))
        seconds = pygame.time.get_ticks() / 1000
        dark = (1 - math.cos(seconds * 2 * math.pi / tm.GLOW_PERIOD)) / 2
        for image, speed, kind in self.images:
            if kind in ("lava", "smoke", "chain"):
                image.draw(canvas, cam_x, cam_y, seconds, dt)
                continue
            if kind == "glow":
                image.set_alpha(int(dark * 255))
            if speed:
                shift = int(seconds * speed) % self.width
                canvas.blit(image, (-cam_x - shift, -cam_y))
                canvas.blit(image, (-cam_x - shift + self.width, -cam_y))
            else:
                canvas.blit(image, (-cam_x, -cam_y))

        for c in self.coins:
            frames = anim_frames("coin", "idle")
            if frames:
                canvas.blit(frames[int(seconds * FPS_ANIM) % len(frames)],
                            (c.rect.x - cam_x - 4, c.rect.y - cam_y - 4))
            else:
                pygame.draw.circle(canvas, (250, 205, 40),
                                   (c.rect.centerx - cam_x, c.rect.centery - cam_y), 4)
                pygame.draw.circle(canvas, (255, 255, 200),
                                   (c.rect.centerx - cam_x - 1, c.rect.centery - cam_y - 1), 1)
        self.draw_item_drops(canvas, cam_x, cam_y, seconds)

        if self.npc:
            npc_key = f"npc{self.level + 1}"
            frames = anim_frames(npc_key, "idle")
            if frames:
                image = frames[int(seconds * FPS_ANIM) % len(frames)]
                blit_sprite(canvas, image, npc_key, self.npc.centerx - cam_x,
                            self.npc.bottom - cam_y, False)
            else:
                canvas.blit(self.npc_sprite, (self.npc.x - cam_x, self.npc.y - cam_y))

        for e in self.enemies:
            if e.dead:
                start = e.fade_start
                alpha = (max(0, int(255 * (1 - (e.dead_t - start) / 0.5)))
                         if e.dead_t > start else 255)
                anim, progress = e.death_pose()
                draw_actor(canvas, e, cam, e.key, anim, e.sprite, e.cfg["color"],
                           alpha, progress)
                continue
            posed = e.pose()
            if posed:                              # quái / boss dùng ảnh theo map
                anim, progress = posed
                alpha = 255
                if getattr(e, "intro_t", 0) > 0:   # boss đang hiện hình: rõ dần
                    alpha = int(255 * max(0.0, 1 - e.intro_t / BOSS_INTRO))
                elif getattr(e, "age", 9.0) < 0.35:
                    alpha = int(255 * e.age / 0.35)
                draw_actor(canvas, e, cam, e.key, anim, e.sprite, e.cfg["color"],
                           alpha, progress)
                e.draw_fx(canvas, cam)
            else:
                if e.flash > 0:
                    anim = "hurt"
                elif e.state in ("windup", "strike", "melee", "w_melee", "w_dash",
                                 "dash", "w_shoot"):
                    anim = "attack"
                elif e.state == "walk" or (e.state == "patrol" and abs(e.vx_now) > 1):
                    anim = "walk"
                else:
                    anim = "idle"
                draw_actor(canvas, e, cam, e.key, anim, e.sprite, e.cfg["color"])
            if e.telegraph or e.state in ("windup", "w_melee", "w_dash", "w_shoot"):
                pygame.draw.rect(canvas, (255, 60, 60), (
                    e.rect.centerx - cam_x - 2, e.rect.top - cam_y - 10, 4, 6))
            if e.state == "summon":
                pulse = 14 + int(4 * math.sin(seconds * 12))
                pygame.draw.ellipse(canvas, (120, 190, 255), pygame.Rect(
                    e.rect.centerx - cam_x - e.rect.w, e.rect.centery - cam_y - pulse * 2,
                    e.rect.w * 2, pulse * 4), 2)
            if not e.is_boss and (e.hp < e.max_hp or e.is_elite):
                half = 18 if e.is_elite else 9           # tinh anh: thanh máu dài hơn, luôn hiện
                pygame.draw.rect(canvas, (40, 0, 0), (
                    e.rect.centerx - cam_x - half, e.rect.top - cam_y - 6, half * 2, 4 if e.is_elite else 3))
                pygame.draw.rect(canvas, (255, 140, 60) if e.is_elite else (60, 220, 80), (
                    e.rect.centerx - cam_x - half, e.rect.top - cam_y - 6,
                    int(half * 2 * max(0, e.hp) / e.max_hp), 4 if e.is_elite else 3))

        for b in self.bullets:
            frames = anim_frames(*b.art[:2]) if b.art else None
            if frames:                             # đạn có hình: lật/quay theo hướng bay
                image = frames[int(b.age * 12) % len(frames)]
                if b.art[2]:
                    image = pygame.transform.flip(image, True, False)
                image = pygame.transform.rotate(
                    image, -math.degrees(math.atan2(b.vy, b.vx)))
                canvas.blit(image, image.get_rect(
                    center=(int(b.x) - cam_x, int(b.y) - cam_y)))
            else:
                pygame.draw.circle(canvas, b.color, (int(b.x) - cam_x, int(b.y) - cam_y),
                                   b.size + 1)

        self.draw_shots(canvas, cam)

        if self.mode == "dead":
            p.t += dt
        blink = self.mode == "play" and p.inv > 0 and int(p.inv * 16) % 2 == 0
        if not blink:
            key, progress = player_art(p), None
            if self.mode == "dead":
                anim, progress = "death", min(1.0, p.t / 0.8)
            elif p.atk and has_weapon():
                # chém bằng vũ khí: thân giữ tư thế đứng/chạy/nhảy, vũ khí vung bên trên
                anim = "jump" if not p.on_ground else ("run" if p.moving else "idle")
            elif p.atk:
                anim = p.atk[0]
                progress = p.atk[1] / attack_time(anim)
                if p.moving and p.on_ground and anim_frames(key, "runattack"):
                    anim = "runattack"
            elif p.cast_t > 0 and anim_frames(key, "punch"):
                anim = "punch"
                progress = 1.0 - p.cast_t / shot_spec(p.char)["recoil"]
            elif p.flash > 0:
                anim, progress = "hurt", 1.0 - min(1.0, p.flash / 0.2)
            elif not p.on_ground:
                # nhảy: khung hình theo vận tốc (lên -> đỉnh -> rơi)
                anim = "jump"
                progress = min(1.0, max(0.0, (p.vy + tm.JUMP_SPEED) / (520 + tm.JUMP_SPEED)))
            else:
                anim = "run" if p.moving else "idle"
            draw_actor(canvas, p, cam, key, anim, None, CHARS[p.char]["color"],
                       progress=progress)
            if p.atk and (p.atk[0] == "punch" or has_weapon()) and self.mode == "play":
                draw_weapon(canvas, p, cam, p.atk[1] / attack_time(p.atk[0]), up=p.atk[0] == "kick")
                draw_slash(canvas, p, cam)
            hit = p.attack_rect()
            if hit and not anim_frames(key, p.atk[0]):
                pygame.draw.rect(canvas, (255, 255, 255), hit.move(-cam_x, -cam_y))
            if p.shield:
                pygame.draw.ellipse(canvas, (110, 180, 255),
                                    p.rect.inflate(10, 10).move(-cam_x, -cam_y), 1)

        hit_frames = anim_frames("weapon", "hit")
        for x, y, t in self.hitfx:
            if hit_frames and int(t * HIT_FPS) < len(hit_frames):
                image = scaled(hit_frames[int(t * HIT_FPS)], HIT_SCALE)
                canvas.blit(image, image.get_rect(center=(int(x) - cam_x, int(y) - cam_y)))

        for s in self.particles:
            pygame.draw.rect(canvas, s[5], (int(s[0]) - cam_x, int(s[1]) - cam_y, 2, 2))

        self.dt = dt
        self.shake = max(0.0, self.shake - 30 * dt)
        if self.shake > 0.4:
            amp = int(self.shake * tm.SCALE)
            ox, oy = random.randint(-amp, amp), random.randint(-amp, amp)
            self.screen.fill((0, 0, 0))
            self.screen.blit(pygame.transform.scale(canvas, self.screen.get_size()), (ox, oy))
        else:
            pygame.transform.scale(canvas, self.screen.get_size(), self.screen)
        self.draw_floaters(dt)
        self.draw_hud()
        self.draw_gesture()
        self.draw_warning()
        self.draw_title(dt)
        if self.fade > 0:
            self.fade = max(0.0, self.fade - dt * 1.6)
            veil = pygame.Surface(self.screen.get_size())
            veil.set_alpha(int(255 * self.fade))
            self.screen.blit(veil, (0, 0))
        self.present(dt)
