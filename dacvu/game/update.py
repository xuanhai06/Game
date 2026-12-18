"""Cập nhật logic mỗi khung hình."""
import pygame

from dacvu.config import *
from dacvu.assets import *
from dacvu.weapon_fx import *
from dacvu.sound import *
from dacvu.maps.tiled_entities import *
from dacvu.input_keys import *
from dacvu.entities import *


class UpdateMixin:
    """Cập nhật logic mỗi khung hình."""

    # ------------------------------------------------ cập nhật
    def update(self, dt, keys, g=None):
        p = self.player
        hp_before = p.hp
        if self.mode == "play":
            self.hint_t = max(0.0, self.hint_t - dt)
        self.combo_t -= dt
        if self.combo_t <= 0:
            self.combo = 0
        if (self.boss and self.boss.alert and not self.boss_intro
                and not self.boss.dead):               # lần đầu boss để ý người chơi
            self.boss_intro = True
            self.sfx.play("warning", min_gap=0.0)
            self.title = ["CẢNH BÁO!", self.boss.cfg["name"], (255, 90, 90), 2.4]
            self.add_shake(7)
        if g:
            keys = MixedKeys(keys, g.move)
            if g.punch:
                self.auto_face(keys)
                self.player_attack("punch")
            elif g.kick:
                self.auto_face(keys)
                self.player_attack("kick")
            if g.shot:
                self.fire_shot()
            if g.heal_hp:
                self.gesture_heal(("hp_s", "hp_b"), "Hết bình máu!")
            if g.heal_mp:
                self.gesture_heal(("food",), "Hết thức ăn (hồi MP)!")
            if g.heal_shield:
                self.gesture_heal(("shield",), "Hết giáp!")
            if g.jump:
                self.jump = True
        if SPIKE_NO_JUMP and p.rect.collidelist(self.hazards) != -1:
            self.jump = False
        p.update(dt, self, keys, self.jump)
        self.jump = False

        rect = p.attack_rect()
        if rect:
            damage = (PUNCH_DMG if p.atk[0] == "punch" else KICK_DMG) * p.power
            for e in self.enemies:
                if id(e) not in p.hit_ids and not e.dead and rect.colliderect(e.rect):
                    p.hit_ids.add(id(e))
                    self.player_hit(e, damage, p.facing)

        for fx in list(self.hitfx):
            fx[2] += dt
            if int(fx[2] * HIT_FPS) >= len(anim_frames("weapon", "hit") or ()):
                self.hitfx.remove(fx)

        self.update_spawner(dt)
        for e in list(self.enemies):
            if (isinstance(e, Monster) and not e.dead
                    and not e.is_elite
                    and (abs(e.rect.centerx - p.rect.centerx) > DESPAWN_DIST
                         or e.rect.top > self.height + 40
                         or (e.age > 20 and not e.is_summon
                             and abs(e.rect.centerx - p.rect.centerx) > SPAWN_DIST[1]))):
                self.enemies.remove(e)       # lạc xa / kẹt / rơi khỏi map: bỏ, sẽ spawn con khác
                continue
            e.update(self, dt)
            if e.dead and e.hp > -9000:
                e.hp = -9999  # đánh dấu đã rớt vàng
                self.drop_gold(e.rect.centerx, e.rect.centery, e.cfg["gold"])
                self.roll_drop(e)
                if e.is_boss:
                    self.sfx.play("boss_die", min_gap=0.0)
                    for other in self.enemies:
                        if other is not e and not other.dead:
                            other.hp = -9999
                    self.clear_t = 0.0
                elif self.spawn_mode and not e.is_summon:
                    self.kills += 1
                    if self.wave == 1 and self.wave_state == "fight":
                        self.wave_kills += 1
            if e.dead and e.dead_t > e.fade_start + 0.5 and not e.is_boss:
                self.enemies.remove(e)

        for b in list(self.bullets):
            b.x += b.vx * dt
            b.y += b.vy * dt
            b.life -= dt
            b.age += dt
            if (b.life <= 0 or b.rect.collidelist(self.solids) != -1
                    or not 0 <= b.x <= self.width):
                self.bullets.remove(b)
            elif b.rect.colliderect(p.rect):
                self.bullets.remove(b)
                if p.hurt(b.dmg, b.x):
                    self.sparks(p.rect.centerx, p.rect.centery, (255, 80, 80))

        self.update_shots(dt)

        for c in list(self.coins):
            c.age += dt
            c.step(0, dt, self.solids, self.width)
            if c.age > 0.4 and c.rect.inflate(10, 10).colliderect(p.rect):
                self.coins.remove(c)
                self.gold += c.value
                self.sfx.play("coin", min_gap=0.04)
                self.popup(c.rect.centerx, c.rect.top - 4, f"+{c.value}", (255, 220, 70), 14)

        self.update_item_drops(dt)

        for s in list(self.particles):
            s[0] += s[2] * dt
            s[1] += s[3] * dt
            s[3] += 400 * dt
            s[4] -= dt
            if s[4] <= 0:
                self.particles.remove(s)

        # gai / vật nguy hiểm: không chết ngay mà bị đốt máu, mỗi SPIKE_TICK giây mất SPIKE_DMG máu
        if p.rect.collidelist(self.hazards) != -1:
            self.burn_t = getattr(self, "burn_t", 0.0) - dt
            if self.burn_t <= 0:
                self.burn_t = SPIKE_TICK
                p.hp = max(0, p.hp - SPIKE_DMG)
                p.flash = 0.2
                if SPIKE_BOUNCE:
                    p.vy = min(p.vy, -SPIKE_BOUNCE)
                self.sparks(p.rect.centerx, p.rect.bottom, (255, 90, 60))
        else:
            self.burn_t = 0.0
        if p.hp < hp_before:
            if p.hp > 0:
                self.sfx.play("hurt")           # chết thì để tiếng thua lo
            lost = hp_before - p.hp
            self.add_shake(min(8, 3 + lost / 5))
            self.popup(p.rect.centerx, p.rect.top - 4, f"-{lost:g}", (255, 90, 90), 20)
            self.combo = 0
        if p.rect.top > self.height or p.hp <= 0:
            p.hp = 0
            if self.mode != "dead":
                p.t = 0.0
                self.sfx.play("lose", min_gap=0.0)
                self.music_pause(True)
            self.mode = "dead"
        if self.boss and self.boss.dead:
            self.clear_t += dt
            if self.clear_t > self.boss.death_time + 0.8:
                self.mode = "clear"
                self.sfx.play("win", min_gap=0.0)
                self.music_pause(True)
                self.finish_level()
        elif not self.boss and not self.spawn_mode and p.rect.right >= self.width - 2:
            self.mode = "clear"
            self.sfx.play("win", min_gap=0.0)
            self.music_pause(True)
            self.finish_level()
