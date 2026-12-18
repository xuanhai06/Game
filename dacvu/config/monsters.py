"""Toàn bộ quái thường, quái tinh anh, bảng MONSTERS và BOSSES từng map."""



# Loại quái thường, nhận theo TÊN TILESET của hình trong layer Enemy.
# kind "melee": đi tuần, thấy người chơi thì lao tới và đánh gần
# kind "ranged": đứng yên, bắn từ xa
ENEMY_TYPES = {
    # speed: tốc độ khi đuổi theo (nhân 1,7) | patrol: tốc độ đi tuần (pixel/giây)
    # patrol_range: đi tuần xa nhất bao nhiêu pixel so với chỗ đứng ban đầu
    # range (xạ thủ): chỉ bắn khi người chơi gần hơn số này, đạn cũng không bay xa hơn
    "Hurt1": dict(name="Lính", kind="melee", hp=3, speed=40, patrol=32, patrol_range=30,
                  chase=10, reach=10, dmg=10, gold=4, color=(190, 60, 60)),
    "Hurt2": dict(name="Xạ thủ", kind="ranged", hp=2, speed=0, patrol=28, patrol_range=70,
                  chase=0, reach=0, range=30, dmg=8, gold=6, color=(150, 70, 190)),
    "Hurt3": dict(name="Lính xung kích", kind="melee", hp=2, speed=52, patrol=40,
                  patrol_range=100, chase=10, reach=10, dmg=12, gold=5,
                  color=(60, 150, 190)),
}

DEFAULT_ENEMY = ENEMY_TYPES["Hurt1"]

MINION = dict(name="Quân tiếp viện", kind="melee", hp=2, speed=42, patrol=30,
              patrol_range=60, chase=10,
              reach=10, dmg=8, gold=2, color=(170, 60, 60))

# Quái thường. Tên file ảnh = <art>_<động tác>_<số khung>.png (đánh số _1 hoặc _01 đều được).
#   kind  melee: đi bộ, đuổi và đánh gần | ranged: đi bộ, đứng xa bắn
#         fly_melee: bay, lao vào cắn   | fly_ranged: bay lơ lửng, bắn từ xa
#   hp: máu | dmg: sát thương mỗi đòn | armor: giáp (0.25 = đòn của người chơi bị giảm 25%) | gold: vàng rơi
#   scale: phóng to/nhỏ ảnh (hộp va chạm tự tính theo ảnh)   weight: độ hay gặp khi spawn
#   windup/strike/recover: giây chuẩn bị / ra đòn (gây sát thương) / nghỉ sau đòn
#   reach: cách bao xa thì bắt đầu đánh    sight: thấy người chơi từ bao xa thì đuổi
#   faces_left: True nếu hình gốc vẽ quay mặt sang TRÁI (bị ngược thì đổi cờ này)
#   hover (quái fly_ranged): độ cao bay so với giữa người chơi (0 = ngang tầm đánh được,
#         số âm = bay cao hơn, ví dụ -36 là bay trên đầu)
#   rest (quái bắn): giây nghỉ giữa hai lần bắn, càng lớn càng bắn thưa
#   vy_mult: tốc độ bay lên xuống (nhân với speed) | recover_rise: bốc lên bao nhiêu sau mỗi đòn
#   anims: động tác logic -> tên động tác trong assets (attack có thể là danh sách để chọn ngẫu nhiên)
MONSTERS = {
    # ---- MAP 1
    "goblin": dict(art="map1_quai_goblin", name="Goblin", kind="melee", hp=4, armor=0.0, speed=62,
                   dmg=11, gold=4, scale=1.0, weight=3, sight=320, reach=18,
                   windup=0.42, strike=0.16, recover=0.6, color=(90, 150, 50),
                   anims=dict(idle="idle", walk="run", attack="attack",
                              hurt="take_hit", death="death")),
    "mushroom": dict(art="map1_quai_mushroom", name="Nấm độc", kind="melee", hp=5, armor=0.1, speed=46,
                     dmg=13, gold=4, scale=1.0, weight=2, sight=300, reach=16,
                     windup=0.5, strike=0.15, recover=0.7, color=(170, 60, 70),
                     anims=dict(idle="idle", walk="run", attack="attack",
                                hurt="take_hit", death="death")),
    "skeleton": dict(art="map1_quai_skeleton", name="Bộ xương", kind="melee", hp=6, armor=0.25, speed=42,
                     dmg=16, gold=6, scale=0.85, body_w=0.6, weight=2, sight=300, reach=26,
                     windup=0.55, strike=0.2, recover=0.8, color=(190, 190, 170),
                     anims=dict(idle="idle", walk="walk", attack="attack",
                                hurt="take_hit", death="death")),
    "flying_eye": dict(art="map1_quai_flying_eye", name="Mắt quỷ", kind="fly_melee", hp=3, armor=0.0,
                       speed=60, dmg=9, gold=4, scale=1.1, weight=2, sight=380, reach=40,
                       windup=0.35, strike=0.28, recover=0.8, color=(120, 80, 50),
                       anims=dict(idle="flight", walk="flight", attack="attack",
                                  hurt="take_hit", death="death")),
    # ---- MAP 2
    "slime": dict(art="map2_quai_slime", name="Slime", kind="melee", hp=5, armor=0.15, speed=32,
                  dmg=9, gold=3, scale=1.2, weight=3, sight=260, reach=22,
                  windup=0.8, strike=0.25, recover=0.8, color=(90, 200, 70),
                  anims=dict(idle="idle", walk="walk", attack="attack",
                             hurt="hurt", death="death")),
    "rat": dict(art="map2_quai_rat", name="Chuột cống", kind="melee", hp=3, armor=0.0, speed=88,
                dmg=6, gold=3, scale=1.2, body_w=0.8, weight=3, sight=340, reach=14,
                windup=0.3, strike=0.15, recover=0.5, color=(70, 70, 90),
                anims=dict(idle="idle", walk="run", attack="attack_bite",
                           hurt="hurt", death="rat_death")),
    "mimic": dict(art="map2_quai_mimic", name="Rương quái", kind="melee", hp=9, armor=0.35, speed=48,
                  dmg=20, gold=7, scale=1.1, weight=1, sight=280, reach=20,
                  windup=0.7, strike=0.25, recover=0.9, color=(150, 110, 130),
                  anims=dict(idle="idle_transformed", walk="walk",
                             attack=["attack_1", "attack_2"], hurt="hurt", death="death")),
    "bat": dict(art="map2_quai_bat", name="Dơi", kind="fly_melee", hp=3, armor=0.0, speed=85, dmg=7,
                gold=4, scale=0.55, body_w=0.8, weight=3, sight=420, reach=36,
                windup=0.3, strike=0.3, recover=0.7, color=(120, 40, 70),
                anims=dict(idle="fly", walk="fly", attack="attack", hurt="hurt", death="death")),
    # ---- MAP 3
    "cthulhu": dict(art="map3_quai_cthulhu", name="Quỷ cánh xanh", kind="melee", hp=7, armor=0.2,
                    speed=45, dmg=15, gold=8, scale=0.75, body_w=0.55, weight=2, sight=360,
                    windup=0.5, strike=0.2, recover=1.0, reach=48, color=(40, 120, 90),   # reach=48: râu dài ra đánh trúng từ xa
                    anims=dict(idle="idle", walk="walk", attack=["attack_1", "attack_2"],
                               hurt="hurt", death="death")),
    "demon_kin": dict(art="map3_quai_demon_kin", name="Nữ quỷ rìu", kind="melee", hp=6, armor=0.2,
                      speed=58, dmg=18, gold=6, scale=0.9, weight=3, sight=320, reach=26,
                      windup=0.7, strike=0.3, recover=0.8, color=(200, 90, 70),
                      anims=dict(idle="idle", walk="walk", attack="attack",
                                 hurt="hurt", death="death")),
    "flying_demon": dict(art="map3_quai_flying_demon", name="Ác quỷ bay", kind="fly_ranged",
                         hp=4, armor=0.0, speed=55, dmg=12, gold=6, scale=0.6, body_w=0.7, weight=2,
                         sight=400, range=150, shot_speed=125, faces_left=True,
                         hover=8, vy_mult=1.8, recover_rise=0, rest=2.0,
                         bullet_art=("map3_quai_flying_demon", "projectile", True),
                         bullet_size=4, windup=0.45, strike=0.15, recover=1.0, reach=0,
                         color=(190, 40, 50),
                         anims=dict(idle="flying", walk="flying", attack="attack",
                                    hurt="hurt", death="death")),
    # ---- Quân do boss map 1 triệu hồi (bóng ma nhỏ, bay)
    "spirit": dict(art="map1_boss_executioner", name="Bóng ma", kind="fly_melee", hp=1,
                   speed=55, dmg=8, gold=1, scale=1.8, body_w=0.8, weight=1, sight=900,
                   reach=26, windup=0.4, strike=0.3, recover=0.8, appear_time=0.6,
                   color=(40, 40, 60),
                   anims=dict(idle="summonidle", walk="summonidle", attack="summonidle",
                              hurt=None, death="summondeath", appear="summonappear")),
}

MAP_MONSTERS = (("goblin", "mushroom", "skeleton", "flying_eye"),     # map 1
                ("slime", "rat", "mimic", "bat"),                      # map 2
                ("cthulhu", "demon_kin", "flying_demon"))              # map 3

# Boss theo thứ tự map 1, 2, 3 (name/hp/dmg/gold: như bản cũ). Mỗi chiêu trong "attacks":
#   kind  melee: chém trước mặt (reach) | area: sóng quanh người (radius, height)
#         shoot: bắn đạn (fire, speed, count, bullet_art)  | laser: charge rồi bắn tia
#         dash: lao thẳng (speed) | summon: gọi quân
#   dur: tổng giây của chiêu   window: đoạn (tỉ lệ 0..1 của dur) gây sát thương
#   gap: chỉ dùng chiêu khi khoảng cách tới người chơi nằm trong (nhỏ nhất, lớn nhất)
#   cooldown: giây phải chờ mới dùng lại   weight: độ hay dùng   anim: động tác trong assets
BOSSES = [
    dict(name="Đao Phủ Hắc Thiết", hp=30, dmg=15, speed=55, dash=True,
         shoot=False, summon=True, gold=60, color=(130, 40, 160),
         armor=0.1, art="map1_boss_executioner", scale=1.25, body_w=0.75, stop_gap=14,
         anims=dict(idle="idle", walk="idle2", death="death", hurt=None),
         summon_types=("spirit",), summon_at=(0.66, 0.33), summon_count=(2, 3),
         attacks=dict(
             melee=dict(kind="melee", anim="attacking", dur=1.05, window=(0.45, 0.75),
                        reach=70, dmg=18, gap=(-999, 45), weight=3),
             skill=dict(kind="area", anim="skill1", dur=1.4, window=(0.55, 0.95),
                        radius=105, height=30, dmg=20, gap=(-999, 150), weight=2,
                        cooldown=4.0),
             summon=dict(kind="summon", anim="summon", dur=1.3, fire=0.6, gap=(-999, 9999)))),
    dict(name="Cự Thạch Khôi", hp=45, dmg=18, speed=50, dash=True,
         shoot=True, summon=False, gold=90, color=(40, 120, 160),
         armor=0.3, art="map2_boss_golem", scale=1.7, body_w=0.9, stop_gap=14,
         anims=dict(idle="idle", walk="walk", death="death", hurt=None),
         attacks=dict(
             punch=dict(kind="melee", anim="arm_attack", dur=0.95, window=(0.5, 0.8),
                        reach=42, dmg=20, gap=(-999, 28), weight=3),
             throw=dict(kind="shoot", anim="arm_throw", dur=0.9, fire=0.72, count=1,
                        speed=210, dmg=16, bullet_art=("map2_boss_golem",
                                                       "arm_projectile_glowing", False),
                        bullet_size=5, gap=(70, 420), cooldown=2.2, weight=3),
             laser=dict(kind="laser", anim=[(0.5, "charge"), (1.0, "glow")], dur=2.4,
                        window=(0.5, 0.88), dmg=20, gap=(40, 600), cooldown=7.0, weight=2,
                        charge_fx="laser_charge", beam_fx="laser_beam",
                        # tia bắn NGANG từ ĐẦU golem:
                        # beam_y = độ cao mắt tính từ chân boss (pixel), beam_dx = lệch ra trước mặt,
                        # beam_h = bề dày vùng gây sát thương, beam_tilt = chếch xuống (True = bắn tréo)
                        origin=(50, 33), beam_y=63, beam_dx=9, beam_h=40, beam_scale=1.4,
                        beam_tilt=False))),
    dict(name="Hỏa Ma Nhầy", hp=60, dmg=20, speed=62, dash=True,
         shoot=True, summon=True, gold=140, color=(170, 70, 30),
         armor=0.2, art="map3_boss_demon_slime", scale=0.85, body_w=0.85, stop_gap=14, faces_left=True,
         anims=dict(idle="idle", walk="walk", death="death", hurt="take_hit"),
         summon_types=("demon_kin", "flying_demon"), summon_at=(0.6, 0.3),
         summon_count=(2, 3),
         attacks=dict(
             cleave=dict(kind="melee", anim="cleave", dur=1.35, window=(0.55, 0.8),
                         reach=62, dmg=24, gap=(-999, 50), weight=3),
             rush=dict(kind="dash", anim="walk", dur=1.1, window=(0.35, 1.0), speed=230,
                       dmg=20, gap=(110, 420), cooldown=3.5, weight=2),
             summon=dict(kind="summon", anim="idle", dur=1.2, fire=0.5, gap=(-999, 9999)))),
]

BOSS_SCALE = 1.9                  # (chỉ dùng khi SPAWN_MODE = False) boss to gấp mấy lần
BOSS_BAR_Y = 100                   # vị trí thanh máu boss (pixel từ mép trên); số càng lớn càng thấp
SUMMON_AT = (0.75, 0.5, 0.25)     # mốc máu boss gọi quân (boss mới dùng "summon_at" riêng)
