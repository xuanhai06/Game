"""Tên file âm thanh / nhạc nền, độ to từng tiếng, âm riêng của từng boss."""



MUSIC_FILE = "Nhac_nen.wav"        # nhạc nền, phát lặp
MUSIC_GAIN = 0.35                  # nhạc nền nhỏ hơn hiệu ứng (0..1); âm lượng chung chỉnh ở Cài đặt

# khóa: (tên file, độ to 0..1). Muốn đổi tiếng nào cho việc nào thì sửa tên file ở đây.
SFX_FILES = {
    "click":        ("Am_thanh_click.wav", 0.55),                    # bấm menu / nút
    "jump":         ("Am_thanh_nhay.wav", 0.60),                     # nhảy
    "slash":        ("Am_thanh_nhan_vat_chem.wav", 0.80),            # chém (J / K)
    "shot":         ("Am_thanh_chuong.wav", 0.80),                   # bắn chưởng (L)
    "hurt":         ("Am_thanh_trung_don.wav", 0.90),                # người chơi trúng đòn
    "coin":         ("Nhat_coin.wav", 0.55),                         # nhặt vàng
    "buy":          ("Am_thanh_mua_vat_pham.wav", 0.80),             # mua đồ ở cửa hàng
    "use_item":     ("Am_thanh_dung_vat_pham.wav", 0.75),            # dùng vật phẩm
    "enemy_attack": ("Am_Thanh_quai_tan_cong.wav", 0.70),            # quái đánh gần
    "enemy_shoot":  ("Am_thanh_quai_ban.wav", 0.70),                 # quái bắn
    "boss1_attack": ("Am_thanh_cam_liem_danh_boss_map_1.wav", 0.90), # boss map 1 vung liềm
    "boss2_laser":  ("Am_thanh_laze_boss_map_2.wav", 0.90),          # boss map 2 bắn laser
    "boss3_attack": ("Am_thanh_danh_boss_map_3.wav", 0.90),          # boss map 3 đánh
    "boss_die":     ("Am_thanh_boss_die.wav", 1.00),                 # boss chết
    "warning":      ("Am_thanh_canh_bao.wav", 0.80),                 # cảnh báo boss sắp tới
    "win":          ("Am_thanh_chien_thang_qua_man.wav", 0.90),      # qua màn
    "lose":         ("Am_thanh_khi_thua.wav", 0.90),                 # thua
}

# Âm riêng cho từng chiêu boss: khóa ảnh boss -> {tên chiêu: (khóa âm, thời điểm phát 0..1 của chiêu)}
BOSS_SFX = {
    "map1_boss_executioner": {"melee": ("boss1_attack", 0.35), "skill": ("boss1_attack", 0.45)},
    "map2_boss_golem": {"punch": ("enemy_attack", 0.40), "throw": ("enemy_shoot", 0.70),
                        "laser": ("boss2_laser", 0.22)},
    "map3_boss_demon_slime": {"cleave": ("boss3_attack", 0.45), "rush": ("boss3_attack", 0.28)},
}
