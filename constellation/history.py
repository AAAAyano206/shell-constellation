"""读 shell 历史：zsh 的扩展格式和 bash 的普通格式都认。"""

from __future__ import annotations

import os
import re
from typing import Iterable, List, Optional

EXTENDED = re.compile(r"^: (\d+):(\d+);(.*)$")


def default_paths() -> List[str]:
    home = os.path.expanduser("~")
    candidates = [
        os.path.join(home, ".zsh_history"),
        os.path.join(home, ".bash_history"),
    ]
    return [path for path in candidates if os.path.exists(path)]


def source_name(paths: Iterable[str]) -> str:
    for path in paths:
        return os.path.basename(path)
    return "history"


def read_commands(paths: Iterable[str], limit: Optional[int] = 20000) -> List[str]:
    commands: List[str] = []
    for path in paths:
        try:
            with open(path, "rb") as handle:
                text = handle.read().decode("utf-8", errors="replace")
        except OSError:
            continue
        for line in text.splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            match = EXTENDED.match(line)
            if match:
                line = match.group(3).strip()
            if not line:
                continue
            commands.append(line)
    if limit is not None and limit > 0:
        commands = commands[-limit:]
    return commands
