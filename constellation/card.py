"""760×420 的夜空：星座连线、星星大小按使用次数。"""

from __future__ import annotations

import os
from typing import Dict, List

from . import sky

FONT = (
    "PingFang SC, Hiragino Sans GB, Noto Sans CJK SC, "
    "Source Han Sans SC, Microsoft YaHei, sans-serif"
)
MONO = "SFMono-Regular, Menlo, Consolas, DejaVu Sans Mono, monospace"


def _esc(text: str) -> str:
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _number(value: int) -> str:
    return "{:,}".format(int(value))


def build_svg(data: Dict[str, object]) -> str:
    width = int(data.get("size", {}).get("width", sky.WIDTH))
    height = int(data.get("size", {}).get("height", sky.HEIGHT))
    clusters: List[Dict[str, object]] = list(data.get("clusters") or [])
    total = int(data.get("total", 0))

    parts: List[str] = []
    parts.append(
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" '
        'viewBox="0 0 %d %d" role="img" aria-label="shell 星座图">'
        % (width, height, width, height)
    )
    parts.append(
        "<defs>"
        '<linearGradient id="night" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#060a1c"/>'
        '<stop offset="0.55" stop-color="#0c1330"/>'
        '<stop offset="1" stop-color="#141033"/>'
        "</linearGradient>"
        '<radialGradient id="nebula-a" cx="0.5" cy="0.5" r="0.5">'
        '<stop offset="0" stop-color="#5a3a8f" stop-opacity="0.42"/>'
        '<stop offset="1" stop-color="#5a3a8f" stop-opacity="0"/>'
        "</radialGradient>"
        '<radialGradient id="nebula-b" cx="0.5" cy="0.5" r="0.5">'
        '<stop offset="0" stop-color="#1a5f80" stop-opacity="0.35"/>'
        '<stop offset="1" stop-color="#1a5f80" stop-opacity="0"/>'
        "</radialGradient>"
        '<radialGradient id="nebula-c" cx="0.5" cy="0.5" r="0.5">'
        '<stop offset="0" stop-color="#8f3a6a" stop-opacity="0.25"/>'
        '<stop offset="1" stop-color="#8f3a6a" stop-opacity="0"/>'
        "</radialGradient>"
        "</defs>"
    )
    parts.append('<rect width="%d" height="%d" fill="url(#night)"/>' % (width, height))
    parts.append('<circle cx="600" cy="70" r="300" fill="url(#nebula-a)"/>')
    parts.append('<circle cx="120" cy="360" r="280" fill="url(#nebula-b)"/>')
    parts.append('<circle cx="420" cy="230" r="220" fill="url(#nebula-c)"/>')

    # 背景碎星
    for index in range(120):
        x = round(sky._rng("bg-x-%d" % index) * width, 1)
        y = round(sky._rng("bg-y-%d" % index) * height, 1)
        radius = round(0.45 + sky._rng("bg-r-%d" % index) * 0.9, 2)
        opacity = round(0.12 + sky._rng("bg-o-%d" % index) * 0.5, 2)
        parts.append(
            '<circle cx="%s" cy="%s" r="%s" fill="#cdd8ff" opacity="%s"/>'
            % (x, y, radius, opacity)
        )

    # 星座连线和星
    for cluster in clusters:
        color = str(cluster.get("color", "#cdd8ff"))
        stars = list(cluster.get("stars") or [])
        if len(stars) >= 2:
            head = stars[0]
            for star in stars[1:]:
                parts.append(
                    '<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" '
                    'stroke-opacity="0.28" stroke-width="1"/>'
                    % (head.get("x"), head.get("y"), star.get("x"), star.get("y"), color)
                )
        for star in stars:
            radius = float(star.get("r", 2.4))
            x, y = star.get("x"), star.get("y")
            parts.append(
                '<circle cx="%s" cy="%s" r="%.1f" fill="%s" opacity="0.08"/>'
                % (x, y, radius * 2.6, color)
            )
            parts.append(
                '<circle cx="%s" cy="%s" r="%.1f" fill="%s" opacity="0.85"/>'
                % (x, y, radius, color)
            )
            if radius >= 5.2:
                parts.append(
                    '<circle cx="%s" cy="%s" r="%.1f" fill="#ffffff" opacity="0.9"/>'
                    % (x, y, radius * 0.42)
                )

        label_pos = cluster.get("label_pos") or cluster.get("center") or {}
        parts.append(
            '<text x="%s" y="%s" text-anchor="middle" font-family="%s" font-size="11" '
            'letter-spacing="2" fill="%s" stroke="#0a0e22" stroke-width="3.2" '
            'stroke-opacity="0.72" paint-order="stroke" opacity="0.92">%s · %s</text>'
            % (
                label_pos.get("x"),
                label_pos.get("y"),
                FONT,
                color,
                _esc(cluster.get("label", "")),
                _number(int(cluster.get("count", 0))),
            )
        )

    # 页眉页脚
    parts.append(
        '<text x="48" y="42" font-family="%s" font-size="12" letter-spacing="3" '
        'fill="#7f8cc0">shell-constellation</text>' % MONO
    )
    source = str(data.get("source", "") or "history")
    parts.append(
        '<text x="%d" y="42" text-anchor="end" font-family="%s" font-size="11" '
        'letter-spacing="1" fill="#6d7aa8">%s 条命令 · %d 个星座</text>'
        % (width - 48, MONO, _number(total), len(clusters))
    )
    parts.append('<line x1="48" y1="58" x2="%d" y2="58" stroke="#2a3560" stroke-width="1" />' % (width - 48))

    parts.append(
        '<text x="48" y="%d" font-family="%s" font-size="11" fill="#5d6894">'
        "★ 越大，用得越多 · 来源 %s</text>" % (height - 22, MONO, _esc(source))
    )
    parts.append(
        '<text x="%d" y="%d" text-anchor="end" font-family="%s" font-size="11" '
        'fill="#5d6894">%d 颗星</text>'
        % (width - 48, height - 22, MONO, int(data.get("unique", 0)))
    )

    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def write_card(path: str, data: Dict[str, object]) -> str:
    directory = os.path.dirname(os.path.abspath(path))
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(build_svg(data))
    return path
