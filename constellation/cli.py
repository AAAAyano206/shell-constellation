"""constellation 命令行：show / snapshot / card / json。"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime
from typing import Dict, List, Optional

from . import __version__, card, core, history, render, sky


class ConstellationError(RuntimeError):
    """用户能看懂的错误。"""


def _common() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument(
        "--history",
        action="append",
        default=argparse.SUPPRESS,
        help="历史文件路径，可以写多次（默认 ~/.zsh_history 和 ~/.bash_history）",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=argparse.SUPPRESS,
        help="最多读多少条命令（默认 20000）",
    )
    parser.add_argument(
        "--snapshot",
        default=argparse.SUPPRESS,
        help="快照路径（默认 .constellation/sky.json）",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        default=argparse.SUPPRESS,
        help="不要颜色",
    )
    return parser


def build_parser() -> argparse.ArgumentParser:
    common = _common()
    parser = argparse.ArgumentParser(
        prog="constellation",
        description="把 shell 历史打捞成一片星空。",
        parents=[common],
    )
    parser.add_argument("--version", action="version", version="shell-constellation " + __version__)
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("show", parents=[common], help="看看现在这片星空（默认命令）")
    subparsers.add_parser(
        "snapshot", parents=[common], help="把历史压成快照（只留命令名和次数）"
    )

    card_parser = subparsers.add_parser("card", parents=[common], help="生成一张星座卡片")
    card_parser.add_argument("-o", "--output", default="constellation.svg", help="输出路径")
    card_parser.add_argument(
        "--from-history", action="store_true", help="忽略快照，直接读历史"
    )

    json_parser = subparsers.add_parser("json", parents=[common], help="把星空吐成 json")
    json_parser.add_argument("--pretty", action="store_true", help="缩进一下")
    return parser


def _load(args: argparse.Namespace, force_history: bool = False) -> Dict[str, object]:
    snapshot = getattr(args, "snapshot", sky.snapshot_path("."))
    if not force_history and not getattr(args, "from_history", False):
        data = sky.load_file(snapshot)
        if data is not None:
            return data

    paths: List[str] = getattr(args, "history", None) or history.default_paths()
    if not paths:
        raise ConstellationError(
            "找不到 shell 历史（~/.zsh_history 或 ~/.bash_history），用 --history 指一个"
        )
    commands = history.read_commands(paths, getattr(args, "limit", 20000))
    if not commands:
        raise ConstellationError("这个历史文件里一条命令都没有：%s" % ", ".join(paths))
    data = core.build(commands)
    data["source"] = history.source_name(paths)
    data["generated"] = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M")
    return data


def cmd_show(args: argparse.Namespace, color: bool) -> int:
    data = _load(args)
    print(render.summary(data, color))
    return 0


def cmd_snapshot(args: argparse.Namespace, color: bool) -> int:
    data = _load(args, force_history=True)
    path = getattr(args, "snapshot", sky.snapshot_path("."))
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2, sort_keys=True)
        handle.write("\n")
    stars = sum(len(cluster.get("stars") or []) for cluster in data.get("clusters") or [])
    print("快照写好了：%s" % os.path.relpath(path))
    print(
        "  %s 条命令 · %d 个星座 · %d 颗星（只存命令名和次数，命令参数不会写进去）"
        % (render._number(int(data.get("total", 0))), len(data.get("clusters") or []), stars)
    )
    return 0


def cmd_card(args: argparse.Namespace, color: bool) -> int:
    data = _load(args)
    sky.layout(data)
    path = card.write_card(getattr(args, "output", "constellation.svg"), data)
    print("星图画好了：%s" % os.path.relpath(path))
    return 0


def cmd_json(args: argparse.Namespace, color: bool) -> int:
    data = _load(args)
    indent = 2 if getattr(args, "pretty", False) else None
    print(json.dumps(data, ensure_ascii=False, indent=indent))
    return 0


COMMANDS = {
    "show": cmd_show,
    "snapshot": cmd_snapshot,
    "card": cmd_card,
    "json": cmd_json,
}


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    command = getattr(args, "command", None) or "show"
    color = (not getattr(args, "no_color", False)) and render.supports_color()
    try:
        return COMMANDS[command](args, color)
    except ConstellationError as exc:
        print("constellation: %s" % exc, file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
