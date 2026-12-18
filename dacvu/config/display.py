"""Cỡ cửa sổ (WINDOW_SCALE, hoặc chạy: python game.py --scale=2) và cỡ ô map."""

import sys
from pathlib import Path


# Độ phóng to cửa sổ game: 1.5 = nhỏ (720x480), 1.9 = vừa (912x608), 2.5 = to. Hoặc chạy:
#   python game.py --scale=2
WINDOW_SCALE = 1.9

for _arg in sys.argv[1:]:
    if _arg.startswith("--scale="):
        try:
            WINDOW_SCALE = float(_arg.split("=", 1)[1])
        except ValueError:
            pass

TILE = 16
