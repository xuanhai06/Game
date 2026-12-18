"""Đường dẫn: thư mục game, assets, file lưu, thư mục âm thanh / giao diện."""

from pathlib import Path


HERE = Path(__file__).resolve().parents[2]   # thư mục gốc của game (chứa game.py)
ASSETS = HERE / "assets"

for _folder in (HERE / "assets" / "assets", HERE / "assets", HERE):   # chịu được cả assets/assets/
    if any((_folder / f"{name}_idle{tail}.png").exists()
           for name in ("ninja", "agent1") for tail in ("_1", "")):
        ASSETS = _folder
        break

SAVE_FILE = HERE / "save.json"

# ---------------------------------------------------------------- ÂM THANH
# Đặt thư mục "Am Thanh" (chứa các file .wav) cạnh game.py. Thiếu file nào thì game im lặng ở chỗ đó, không lỗi.
SOUND_DIRS = (HERE / "Am Thanh", HERE / "Am Thanh" / "Am Thanh", HERE / "Am_Thanh",
              HERE / "sounds", ASSETS, HERE)

UI_DIRS = (HERE / "Giao Dien", HERE / "Giao_Dien", ASSETS, HERE)
