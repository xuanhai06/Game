# Cấu trúc mã nguồn - Đặc vụ bóng đêm

Chạy game như cũ: `python game.py` (cần `pip install pygame-ce pytmx`, camera: `opencv-python mediapipe`).
Thư mục ảnh/âm thanh/map (`assets/`, `Am Thanh/`, `Giao Dien/`, `fonts/`, `map_*.tmx`, `background.tmx`) để cạnh `game.py` như trước.

## Muốn sửa gì thì mở file nào

| Muốn sửa | File |
|---|---|
| Cốt truyện, lời thoại NPC, tên NPC | `dacvu/config/story.py` |
| Tên màn, nhiệm vụ, chấm sao, vị trí NPC | `dacvu/config/levels.py` |
| Nhân vật (máu/sát thương/giáp), skin, các loại chưởng | `dacvu/config/characters.py` |
| Quái thường, boss, quân gọi thêm | `dacvu/config/monsters.py` |
| 3 đợt quái, tinh anh, tốc độ spawn, cảnh báo boss | `dacvu/config/waves.py` |
| Vật phẩm, nâng cấp cửa hàng, vật phẩm quái rơi | `dacvu/config/items.py` |
| Máu, mana, giáp người chơi | `dacvu/config/player_stats.py` |
| Sát thương chém, chí mạng, vũ khí, vệt chém, gai | `dacvu/config/combat_config.py` |
| Tên file âm thanh, độ to từng tiếng | `dacvu/config/audio_config.py` |
| Màu giao diện, tên game ở menu | `dacvu/config/ui_theme.py` |
| Cỡ cửa sổ | `dacvu/config/display.py` |
| Đường dẫn thư mục | `dacvu/config/paths.py` |

## Phần xử lý (logic)

- `game.py` - file chạy, chỉ có `main()`
- `dacvu/assets.py` - nạp ảnh/hoạt ảnh, vẽ sprite
- `dacvu/weapon_fx.py` - vung vũ khí, vệt chém
- `dacvu/sound.py` - `SoundBank` (âm thanh)
- `dacvu/input_keys.py` - gộp phím với cử chỉ tay
- `dacvu/maps/loader.py` - nạp map Tiled; `effects.py` lửa/khói/xích; `tiled_entities.py` đọc layer Enemy/Boss/NPC
- `dacvu/entities/` - `actor` (nền), `player`, `enemy` (quái cũ + boss cũ), `monster` (quái theo map), `boss_monster`, `projectiles` (chưởng, đạn), `pickups` (vàng, vật rơi)
- `dacvu/game/` - lớp `Game` ghép từ các mixin:
  `core` (vòng lặp), `save`, `level_loader`, `spawner` (3 đợt + boss), `combat`, `drops`, `dialog`, `audio`,
  `screen` (chuyển cảnh), `menu`, `story_ui`, `level_select` (chọn màn + sao), `ui_widgets`, `input_handler`,
  `shop`, `pause`, `hud`, `effects`, `update`, `render`
- `gesture/` - camera: `config.py` (độ nhạy), `poses.py` (nhận dạng cử chỉ), `controller.py` (luồng camera)
- `map_1.tmx`, `map_2.tmx`, `map_3.tmx`, `background.tmx` - các map Tiled (tileset .tsx trỏ về thư mục Pictures của cậu; thiếu thì chạy `python fix_paths.py`)
- `test_map.py` - chạy thử map riêng; `fix_paths.py`, `kiem_tra_camera.py` - công cụ, giữ nguyên

Ghi chú: file cũ `gesture.py` phải xóa (đã thành thư mục `gesture/`).
