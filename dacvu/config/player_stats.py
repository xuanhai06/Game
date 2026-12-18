"""Chỉ số người chơi: máu, mana, giáp, kích thước thân, tự quay mặt khi đánh."""



# ---------------------------------------------------------------- CHỈ SỐ
PW, PH = 14, 35                    # kích thước thân nhân vật chính (pixel)

AUTO_FACE_RANGE = 110              # đứng yên bấm đánh: tự quay về phía quái trong khoảng này (pixel)
AUTO_FACE_DY = 60                  # ...và chênh lệch độ cao tối đa (pixel)
PLAYER_HP = 160                    # máu tối đa của người chơi
START_GOLD = 0
BAG_MAX = 5

# ---- mana (thanh xanh dưới thanh máu): bắn chưởng (phím L) tốn mana, hết thì không bắn được
MANA_MAX = 100                     # mana tối đa

MANA_FOOD = 40                     # mana hồi khi ăn thức ăn (phím 6)
MANA_REGEN_EVERY = 2.0             # cứ mỗi bấy nhiêu giây mana tự hồi 1 lần (0 = không tự hồi)
MANA_REGEN_AMOUNT = 2              # mỗi lần tự hồi được bấy nhiêu mana (2 mana mỗi 2 giây)
MANA_SHOT = 10                     # mana tốn mỗi lần bắn chưởng (mọi loại chưởng)
HINT_TIME = 12.0                   # giây hiện dòng hướng dẫn phím (2 giây cuối mờ dần)
ARMOR_ITEM_RESTORE = 30            # dùng vật phẩm Giáp thì hồi bấy nhiêu độ bền giáp (không vượt mức tối đa)
ARMOR_LOSS_PER_HIT = 3            # mỗi lần quái đánh trúng, thanh giáp mất bấy nhiêu (trên 100)
ARMOR_BASE = 100                   # độ bền giáp tối đa lúc chưa nâng cấp
DEF_CAP = 0.75                     # DEF tối đa (nhân vật + nâng cấp): giảm tối đa 75% sát thương
