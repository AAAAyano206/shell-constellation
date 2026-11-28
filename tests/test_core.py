import json
import os

import pytest

from constellation import card, core, history, sky


def test_read_plain_and_extended(tmp_path):
    plain = tmp_path / "plain.txt"
    plain.write_text("ls\ngit status\n\n# comment\n", encoding="utf-8")
    extended = tmp_path / "ext.txt"
    extended.write_text(
        ": 1700000000:0;git commit -m 'x'\n: 1700000001:12;python -V\n", encoding="utf-8"
    )
    assert history.read_commands([str(plain)]) == ["ls", "git status"]
    assert history.read_commands([str(extended)]) == ["git commit -m 'x'", "python -V"]


def test_limit_keeps_the_tail(tmp_path):
    path = tmp_path / "h.txt"
    path.write_text("\n".join("cmd%d" % i for i in range(10)), encoding="utf-8")
    assert history.read_commands([str(path)], limit=3) == ["cmd7", "cmd8", "cmd9"]


def test_missing_file_is_ignored(tmp_path):
    assert history.read_commands([str(tmp_path / "nope.txt")]) == []


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("git commit -m 'hello'", "git commit"),
        ("  ls -la  ", "ls"),
        ("sudo apt install curl", "apt"),
        ("for f in *", ""),
        ("./build.sh", ""),
        ("git push ma-user@example.com:repo", "git push"),
        ("FOO=bar python x.py", "python"),
        ("cat a.txt | grep x", "cat"),
        ("/usr/bin/brew update", "brew update"),
        ("", ""),
        ("   ", ""),
        ("git --version", "git"),
    ],
)
def test_normalize(raw, expected):
    assert core.normalize(raw) == expected


def test_cluster_key():
    assert core.cluster_key("git commit") == "git"
    assert core.cluster_key("python x.py") == "python"
    assert core.cluster_key("brew install x") == "package"
    assert core.cluster_key("你好") == "misc"


def test_build_counts_and_limits():
    commands = ["git status"] * 5 + ["git commit"] * 3 + ["ls"] * 2 + ["vim x.py"]
    data = core.build(commands, star_limit=2)
    assert data["total"] == 11
    assert data["unique"] == 4
    keys = [cluster["key"] for cluster in data["clusters"]]
    assert keys[0] == "git"
    git_cluster = data["clusters"][0]
    assert git_cluster["count"] == 8
    assert len(git_cluster["stars"]) == 2
    assert git_cluster["stars"][0] == {"name": "git status", "count": 5}


def test_build_empty():
    data = core.build([])
    assert data["total"] == 0
    assert data["clusters"] == []


def test_layout_is_deterministic_and_inside_the_frame():
    commands = ["git status"] * 9 + ["python a.py"] * 4 + ["ls"] * 3 + ["vim x"]
    data = sky.layout(core.build(commands))
    again = sky.layout(core.build(commands))
    assert json.dumps(data["clusters"], sort_keys=True) == json.dumps(again["clusters"], sort_keys=True)

    for cluster in data["clusters"]:
        assert 0 <= cluster["center"]["x"] <= sky.WIDTH
        assert 0 <= cluster["center"]["y"] <= sky.HEIGHT
        for star in cluster["stars"]:
            assert 40 <= star["x"] <= sky.WIDTH - 40
            assert 60 <= star["y"] <= sky.HEIGHT - 60
            assert 2.0 <= star["r"] <= 8.0


def test_snapshot_roundtrip(tmp_path):
    data = core.build(["git status", "ls"])
    path = sky.save_snapshot(data, str(tmp_path))
    assert os.path.exists(path)
    loaded = sky.load_snapshot(str(tmp_path))
    assert loaded["total"] == 2
    assert "git" in [cluster["key"] for cluster in loaded["clusters"]]


def test_load_snapshot_missing(tmp_path):
    assert sky.load_snapshot(str(tmp_path)) is None


def test_card_contains_labels(tmp_path):
    data = sky.layout(core.build(["git status"] * 3 + ["python a.py"]))
    path = card.write_card(str(tmp_path / "sky.svg"), data)
    svg = open(path, encoding="utf-8").read()
    assert svg.startswith("<svg")
    assert 'width="760"' in svg and 'height="420"' in svg
    assert "猎户座" in svg
    assert "天琴座" in svg
