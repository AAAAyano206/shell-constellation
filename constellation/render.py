"""终端里的星座表。"""

from __future__ import annotations

import os
import sys
from typing import Dict, List, Sequence, TextIO

RESET = "\033[0m"
DIM = "\033[2m"
BOLD = "\033[1m"
ACCENT = "\033[38;5;183m"


def supports_color(stream: TextIO = sys.stdout) -> bool:
    if os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("FORCE_COLOR"):
        return True
    try:
        return bool(stream.isatty())
    except Exception:
        return False


def paint(text: str, code: str, enabled: bool) -> str:
    return "%s%s%s" % (code, text, RESET) if enabled else text


def _bar(count: int, biggest: int, width: int = 16) -> str:
    if biggest <= 0:
        return "·"
    filled = max(1, int(round(count / biggest * width)))
    return "✦" * filled + "·" * (width - filled)


def summary(data: Dict[str, object], color: bool = False) -> str:
    clusters: List[Dict[str, object]] = list(data.get("clusters") or [])
    total = int(data.get("total", 0))
    source = str(data.get("source", ""))
    name = "shell-constellation" + ((" · " + source) if source else "")
    rows = [paint("🌌 " + name, DIM, color), ""]
    if not clusters:
        rows.append("  夜空里一颗星都没有，先去敲几行命令吧 ฅ(・ω・ฅ)")
        return "\n".join(rows)

    stars = sum(len(cluster.get("stars") or []) for cluster in clusters)
    rows.append(
        paint("   从 %s 条命令里，打捞起 %d 个星座 · %d 颗星" % (_number(total), len(clusters), stars), DIM, color)
    )
    rows.append("")

    biggest = max(int(cluster.get("count", 0)) for cluster in clusters)
    for cluster in clusters:
        label = str(cluster.get("label", ""))
        key = str(cluster.get("key", ""))
        count = int(cluster.get("count", 0))
        rows.append(
            "   %s  %-8s %s  %s"
            % (
                paint(label, BOLD, color),
                paint(key, DIM, color),
                _bar(count, biggest),
                _number(count),
            )
        )

    top: List[Dict[str, object]] = []
    for cluster in clusters:
        top.extend(list(cluster.get("stars") or []))
    top.sort(key=lambda star: (-int(star.get("count", 0)), str(star.get("name", ""))))
    if top:
        rows.append("")
        name_bits = ["%s ×%s" % (star.get("name"), _number(int(star.get("count", 0)))) for star in top[:3]]
        rows.append(paint("   最亮的星：" + " · ".join(name_bits), ACCENT, color))
    return "\n".join(rows)


def _number(value: int) -> str:
    return "{:,}".format(value)
