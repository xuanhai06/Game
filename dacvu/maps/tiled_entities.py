"""Đọc layer Enemy / Boss / NPC trong file .tmx."""
import xml.etree.ElementTree as ET
from pathlib import Path

import pygame

from dacvu.maps import loader as tm
from dacvu.config import *


# ---------------------------------------------------------------- ĐỌC MAP
def read_entities(path):
    """Đọc layer Enemy, Boss, NPC: trả về {tên layer: [(tên tileset, [ô...])]}."""
    root = ET.parse(path).getroot()
    sets = sorted((int(t.get("firstgid")),
                   Path(t.get("source").replace("\\", "/")).stem)
                  for t in root.findall("tileset"))

    def tileset_of(gid):
        name = None
        for first, set_name in sets:
            if gid >= first:
                name = set_name
        return name

    found = {}
    for layer in root.findall("layer"):
        lname = layer.get("name").lower()
        if lname not in tm.ENTITY_LAYERS:
            continue
        width = int(layer.get("width"))
        values = [int(v) & 0x0FFFFFFF
                  for v in layer.find("data").text.replace("\n", "").split(",")
                  if v.strip()]
        cells = {(i % width, i // width): tileset_of(g)
                 for i, g in enumerate(values) if g}
        groups, seen = [], set()
        for start in sorted(cells):
            if start in seen:
                continue
            seen.add(start)
            stack, group = [start], []
            while stack:
                x, y = stack.pop()
                group.append((x, y))
                for near in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if near in cells and near not in seen and cells[near] == cells[start]:
                        seen.add(near)
                        stack.append(near)
            groups.append((cells[start], group))
        found[lname] = groups
    return found
