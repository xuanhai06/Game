"""Hệ thống 3 đợt, tốc độ spawn quái, tinh anh, cảnh báo và hiện hình boss."""



# ---------------------------------------------------------------- QUÁI SPAWN NGẪU NHIÊN + BOSS
# SPAWN_MODE = True : quái tự xuất hiện ngẫu nhiên quanh người chơi. Diệt đủ KILLS_FOR_BOSS
#                     con thì boss xuất hiện, toàn bộ quái còn lại chết hết, chỉ còn boss.
#                     (quái / boss đặt sẵn trong layer Enemy, Boss của Tiled sẽ bị bỏ qua)
# SPAWN_MODE = False: dùng quái và boss đặt sẵn trong Tiled như bản cũ.
SPAWN_MODE = True

KILLS_FOR_BOSS = (12, 16, 20)      # (không còn dùng: đã chuyển sang hệ thống 3 đợt bên dưới)

# ---- 3 ĐỢT trước khi gọi boss: 1) làm nóng  2) trụ vững, quái ra cụm  3) quái tinh anh + quân theo sau
WAVE_BREAK = 5.0                   # giây nghỉ giữa các đợt

WAVE1_KILLS = (6, 6, 6)            # đợt 1: diệt bao nhiêu quái (map 1, 2, 3)
WAVE2_TIME = (30.0, 30.0, 30.0)    # đợt 2: trụ vững bao nhiêu giây
WAVE2_CLUSTER = (7.0, 10.0)        # đợt 2: khoảng giây giữa hai cụm quái
WAVE2_CLUSTER_SIZE = (4, 5)        # đợt 2: mỗi cụm mấy con (chia ra hai phía)
WAVE2_SPAWN_EVERY = (1.6, 2.6)     # đợt 2: quái lẻ xen giữa các cụm
WAVE2_MAX_ALIVE = (7, 8, 8)         # đợt 2: số quái tối đa cùng lúc
WAVE2_AIR_BONUS = 2.5              # đợt 2: quái bay / bắn xa dễ xuất hiện hơn bấy nhiêu lần
ELITE_HP = (14, 18, 22)            # đợt 3: máu quái tinh anh (map 1, 2, 3)
ELITE_DMG_MULT = 1.5               # nhân sát thương
ELITE_SCALE_MULT = 1.5             # to hơn bấy nhiêu lần
ELITE_GOLD = (30, 40, 50)          # vàng rơi khi hạ tinh anh
ELITE_TINT = (255, 150, 110)       # màu nhuộm (đổi màu để dễ nhận ra)
ELITE_ESCORTS = (3, 4, 4)          # quân nhỏ đi theo lúc đầu
ELITE_REFILL = 7.0                 # giây: ít quân nhỏ quá thì gọi thêm 1 con
MAX_ALIVE = (5, 6, 6)              # số quái tối đa cùng lúc trên màn hình
SPAWN_EVERY = (1.4, 3.0)           # khoảng giây giữa hai lần quái xuất hiện (chọn ngẫu nhiên)
SPAWN_DIST = (210, 400)            # quái hiện cách người chơi bao nhiêu pixel (ngoài mép màn)
DESPAWN_DIST = 720                 # quái lạc quá xa người chơi thì biến mất (không tính điểm)
BOSS_DIST = (170, 260)             # boss hiện cách người chơi bao nhiêu pixel
BOSS_INTRO = 1.6                   # giây boss hiện hình lúc đầu (chưa đánh được, chưa đánh người)
BOSS_WARNING = 3.0                 # giây cảnh báo (viền đỏ nhấp nháy) trước khi boss xuất hiện
