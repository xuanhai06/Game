"""Sửa đường dẫn tileset (.tsx) trong các file map .tmx.

Dùng khi game báo: Cannot find tileset file ...
Chạy:  python fix_paths.py
Công cụ tìm các file .tsx trong thư mục này, Pictures, Downloads, Documents,
Desktop và các ổ D:, E:, rồi sửa đường dẫn trong map_1/2/3.tmx.
File gốc được lưu thành .bak trước khi sửa.
"""
import os
import re
import shutil
import string
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAPS = ["map_1.tmx", "map_2.tmx", "map_3.tmx"]
SKIP = {"anaconda", "windows", "program files", "program files (x86)", "node_modules",
        ".git", "appdata", "site-packages", "$recycle.bin", "system volume information"}

roots = [HERE, HERE.parent] + [Path.home() / n for n in
                               ("Pictures", "Downloads", "Documents", "Desktop")]
roots += [Path(f"{d}:/") for d in "DE" if Path(f"{d}:/").exists()]

print("Đang tìm file .tsx, đợi một chút...")
found = {}
for root in roots:
    if not root.exists():
        continue
    for folder, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d.lower() not in SKIP]
        for name in files:
            if name.lower().endswith(".tsx"):
                found.setdefault(name.lower(), Path(folder) / name)

missing = set()
for name in MAPS:
    path = HERE / name
    if not path.exists():
        print("Không thấy", name)
        continue
    text = path.read_text(encoding="utf-8")
    original = text

    def fix(match):
        source = match.group(2)
        if (path.parent / source.replace("\\", "/")).exists():
            return match.group(0)
        target = found.get(Path(source.replace("\\", "/")).name.lower())
        if not target:
            missing.add(Path(source.replace("\\", "/")).name)
            return match.group(0)
        return match.group(1) + os.path.relpath(target, path.parent).replace("\\", "/") + match.group(3)

    def drop_unused(text):
        """Bỏ tileset đã bị xóa khỏi máy nếu không có tile nào dùng nó."""
        sets = [(int(m.group(1)), m.group(2), m)
                for m in re.finditer(r'<tileset firstgid="(\d+)" source="([^"]+)"\s*/>', text)]
        gids = [int(v) & 0x0FFFFFFF for d in re.findall(r"<data[^>]*>(.*?)</data>", text, re.S)
                for v in re.findall(r"\d+", d)]
        for i, (first, source, match) in enumerate(reversed(sets)):
            index = len(sets) - 1 - i
            last = sets[index + 1][0] - 1 if index + 1 < len(sets) else 10 ** 9
            gone = not (path.parent / source.replace("\\", "/")).exists() \
                and Path(source.replace("\\", "/")).name.lower() not in found
            if gone and not any(first <= g <= last for g in gids):
                print("  Bỏ tileset đã xóa, không ai dùng:", Path(source).name)
                text = text[:match.start()] + text[match.end():]
        return text

    text = drop_unused(text)
    new = re.sub(r'(<tileset[^>]*?source=")([^"]+)(")', fix, text)
    if new != original:
        shutil.copy(path, path.with_suffix(".tmx.bak"))
        path.write_text(new, encoding="utf-8")
        print("Đã sửa", name)
    else:
        print("Không cần sửa", name)

if missing:
    print("\nKHÔNG TÌM THẤY các file sau, cậu cần tìm hoặc làm lại trong Tiled:")
    for name in sorted(missing):
        print("  -", name)
else:
    print("\nXong. Chạy lại: python game.py")
