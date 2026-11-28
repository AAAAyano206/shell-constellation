"""星星摆在哪里：确定性的布局，不会每次都跳来跳去。"""

from __future__ import annotations

import hashlib
import json
import math
import os
from typing import Dict, List, Optional

SNAPSHOT_DIR = ".constellation"
SNAPSHOT_NAME = "sky.json"

WIDTH = 760
HEIGHT = 420


def snapshot_path(root: str = ".") -> str:
    return os.path.join(root, SNAPSHOT_DIR, SNAPSHOT_NAME)


def load_file(path: str) -> Optional[Dict[str, object]]:
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict) or not isinstance(data.get("clusters"), list):
        return None
    return data


def load_snapshot(root: str = ".") -> Optional[Dict[str, object]]:
    return load_file(snapshot_path(root))


def save_snapshot(data: Dict[str, object], root: str = ".") -> str:
    path = snapshot_path(root)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2, sort_keys=True)
        handle.write("\n")
    return path


def _rng(seed: str) -> float:
    digest = hashlib.sha256(seed.encode("utf-8")).digest()
    return int.from_bytes(digest[:4], "big") / 0xFFFFFFFF


def _jitter(seed: str, amplitude: float) -> float:
    return (_rng(seed) * 2 - 1) * amplitude


def layout(data: Dict[str, object], width: int = WIDTH, height: int = HEIGHT) -> Dict[str, object]:
    """给每个星座和每颗星算坐标，原地修改并返回 data。"""
    clusters: List[Dict[str, object]] = list(data.get("clusters") or [])
    total = len(clusters)
    if total == 0:
        return data

    cx, cy = width / 2.0, height / 2.0 - 10
    rx, ry = 252.0, 108.0

    for index, cluster in enumerate(clusters):
        key = str(cluster.get("key", index))
        angle = -math.pi / 2 + 2 * math.pi * index / total + _jitter(key + "-a", 0.22)
        ccx = cx + rx * math.cos(angle) + _jitter(key + "-x", 12)
        ccy = cy + ry * math.sin(angle) + _jitter(key + "-y", 8)
        cluster["center"] = {"x": round(ccx, 1), "y": round(ccy, 1)}

        stars: List[Dict[str, object]] = list(cluster.get("stars") or [])
        count = max(len(stars), 1)
        for position, star in enumerate(stars):
            name = str(star.get("name", position))
            base = 2 * math.pi * position / count + _jitter(name + "-b", 0.55)
            radius = 12.0 + 20.0 * _rng(name + "-r")
            x = ccx + radius * math.cos(base)
            y = ccy + radius * 0.8 * math.sin(base)
            star["x"] = round(min(max(x, 46), width - 46), 1)
            star["y"] = round(min(max(y, 74), height - 78), 1)
            star["r"] = round(min(7.2, 2.0 + math.log2(int(star.get("count", 1)) + 1) * 0.95), 2)

        # 标签统一放在星座下方，和自己的星星留出空隙
        top_star = min(float(star["y"]) for star in stars) if stars else ccy
        bottom_star = max(float(star["y"]) for star in stars) if stars else ccy
        ly = bottom_star + 26
        if ly > height - 54:
            ly = top_star - 26
        lx = min(max(ccx, 84), width - 84)
        cluster["label_pos"] = {"x": round(lx, 1), "y": round(ly, 1)}

    data["clusters"] = clusters
    data["size"] = {"width": width, "height": height}
    return data


def positions(data: Dict[str, object]) -> List[Dict[str, object]]:
    """展开成 (cluster, star) 列表，方便渲染和测试。"""
    rows: List[Dict[str, object]] = []
    for cluster in data.get("clusters") or []:
        for star in cluster.get("stars") or []:
            rows.append(
                {
                    "cluster": cluster.get("key"),
                    "label": cluster.get("label"),
                    "color": cluster.get("color"),
                    "name": star.get("name"),
                    "count": star.get("count"),
                    "x": star.get("x"),
                    "y": star.get("y"),
                    "r": star.get("r"),
                }
            )
    return rows
