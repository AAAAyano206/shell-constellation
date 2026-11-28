"""把一条条命令归到星座里，并统计每颗星有多亮。"""

from __future__ import annotations

import os
import re
import shlex
from typing import Dict, Iterable, List, Sequence, Tuple

# (key, 星座名, 颜色, 这个星座认识哪些命令)
FAMILIES: Sequence[Tuple[str, str, str, Sequence[str]]] = (
    ("git", "猎户座", "#f2b45e", ("git",)),
    (
        "python",
        "天琴座",
        "#7fd1ff",
        (
            "python", "python3", "ipython", "pip", "pip3", "uv", "pytest", "poetry",
            "conda", "pyenv", "ruff", "mypy", "jupyter", "black", "isort",
        ),
    ),
    (
        "node",
        "双子座",
        "#9ee493",
        ("node", "npm", "pnpm", "yarn", "npx", "deno", "bun", "tsc", "vite"),
    ),
    (
        "docker",
        "仙后座",
        "#8fa8ff",
        ("docker", "kubectl", "podman", "helm", "minikube", "docker-compose"),
    ),
    (
        "files",
        "小熊座",
        "#c9b6ff",
        (
            "ls", "cd", "cp", "mv", "rm", "mkdir", "rmdir", "touch", "find", "cat",
            "less", "more", "head", "tail", "grep", "rg", "wc", "du", "df", "pwd",
            "chmod", "chown", "ln", "open", "tree", "bat", "fd", "stat", "diff",
            "sort", "uniq", "xargs", "sed", "awk", "tar", "zip", "unzip",
        ),
    ),
    (
        "editor",
        "天猫座",
        "#ff9ec7",
        ("vim", "nvim", "vi", "nano", "emacs", "code", "cursor", "subl", "zed", "micro"),
    ),
    (
        "network",
        "天鹅座",
        "#7be0d6",
        (
            "curl", "wget", "ssh", "scp", "sftp", "rsync", "ping", "nc", "telnet",
            "dig", "nslookup", "host", "http", "gh", "git-remote", "open",
        ),
    ),
    (
        "package",
        "大熊座",
        "#ffb3a7",
        ("brew", "apt", "apt-get", "dnf", "yum", "pacman", "pipx", "mas", "snap", "port"),
    ),
    ("rust", "御夫座", "#ffcf7a", ("cargo", "rustc", "rustup")),
    ("go", "天鹰座", "#8ee6ff", ("go", "gofmt", "golangci-lint")),
    (
        "system",
        "乌鸦座",
        "#b9c3d9",
        (
            "sudo", "systemctl", "launchctl", "ps", "kill", "killall", "top", "htop",
            "uptime", "date", "whoami", "uname", "sw_vers", "defaults", "env",
            "export", "alias", "source", "echo", "history", "clear", "exit", "man",
            "help", "which", "type", "su", "bash", "sh", "zsh", "printf", "sleep",
            "true", "false", "test",
        ),
    ),
    ("misc", "小马座", "#d6c6ff", ()),
)

META: Dict[str, Tuple[str, str]] = {key: (label, color) for key, label, color, _ in FAMILIES}

LOOKUP: Dict[str, str] = {}
for _key, _label, _color, _words in FAMILIES:
    for _word in _words:
        LOOKUP.setdefault(_word, _key)

# 这些命令保留两级，星星才分得清
SHELL_KEYWORDS = {
    "for", "do", "done", "if", "then", "elif", "else", "fi", "while", "until",
    "case", "esac", "function", "select", "in", "{", "}", "[[", "]]", "!",
}

MULTI_WORD = {
    "git", "docker", "npm", "pnpm", "yarn", "uv", "pip", "pip3", "brew", "cargo",
    "go", "kubectl", "gh", "poetry", "conda", "systemctl", "launchctl", "rustup",
}

PREFIXES = {"sudo", "time", "nohup", "command", "exec", "nice", "env"}

SPLIT = re.compile(r"[|;&<>]+")
ASSIGN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")


def normalize(raw: str) -> str:
    """把一整行命令压成一颗星的名字，例如 "git commit -m 'x'" -> "git commit"。"""
    try:
        segment = SPLIT.split(str(raw).strip(), maxsplit=1)[0].strip()
    except Exception:
        return ""
    if not segment:
        return ""
    try:
        tokens = shlex.split(segment, posix=True)
    except ValueError:
        tokens = segment.split()
    while tokens and (tokens[0] in PREFIXES or ASSIGN.match(tokens[0])):
        tokens = tokens[1:]
    if not tokens:
        return ""
    head = os.path.basename(tokens[0].rstrip("/")) or tokens[0]
    # 粘贴多行代码时留下的碎片，不算星星
    if head.startswith(("-", "`")) or head in {"\\", "|", "&&", "||", ";"}:
        return ""
    if head in SHELL_KEYWORDS or "@" in head or "." in head:
        return ""
    if head in MULTI_WORD and len(tokens) > 1 and not tokens[1].startswith("-"):
        head = "%s %s" % (head, tokens[1])
    return head[:42]


def cluster_key(name: str) -> str:
    head = name.split(" ", 1)[0]
    if head.startswith("./"):
        return "misc"
    return LOOKUP.get(head, "misc")


def build(commands: Iterable[str], star_limit: int = 12) -> Dict[str, object]:
    counts: Dict[str, int] = {}
    for raw in commands:
        name = normalize(raw)
        if not name:
            continue
        counts[name] = counts.get(name, 0) + 1
    if not counts:
        return {"version": 1, "total": 0, "unique": 0, "clusters": []}

    grouped: Dict[str, List[Tuple[str, int]]] = {}
    for name, count in counts.items():
        grouped.setdefault(cluster_key(name), []).append((name, count))

    clusters: List[Dict[str, object]] = []
    for key, stars in grouped.items():
        stars.sort(key=lambda item: (-item[1], item[0]))
        label, color = META.get(key, META["misc"])
        clusters.append(
            {
                "key": key,
                "label": label,
                "color": color,
                "count": sum(count for _, count in stars),
                "stars": [
                    {"name": name, "count": count}
                    for name, count in stars[:star_limit]
                ],
            }
        )

    clusters.sort(key=lambda row: (-int(row["count"]), str(row["key"])))
    return {
        "version": 1,
        "total": sum(counts.values()),
        "unique": len(counts),
        "clusters": clusters,
    }
