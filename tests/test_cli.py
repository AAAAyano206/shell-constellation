import json
import os

import pytest

from constellation import sky
from constellation.cli import main

SAMPLE = "\n".join(
    [": 1700000000:0;git status"] * 6
    + [": 1700000001:0;git commit -m 'x'"] * 4
    + [": 1700000002:0;python train.py"] * 3
    + [": 1700000003:0;ls -la"] * 2
    + [": 1700000004:0;vim notes.md"]
)


@pytest.fixture()
def hist(tmp_path):
    path = tmp_path / "zsh_history"
    path.write_text(SAMPLE + "\n", encoding="utf-8")
    return str(path)


def test_show_prints_clusters(hist, tmp_path, capsys):
    assert main(["--history", hist, "--no-color", "--snapshot", str(tmp_path / "none.json")]) == 0
    out = capsys.readouterr().out
    assert "猎户座" in out
    assert "天琴座" in out
    assert "最亮的星" in out
    assert "git commit" in out


def test_show_without_history_errors(tmp_path, capsys):
    plain = tmp_path / "empty"
    plain.mkdir()
    code = main(["--history", str(plain / "nope"), "--no-color", "--snapshot", str(plain / "none.json")])
    err = capsys.readouterr().err
    assert code == 2
    assert "找不到" in err or "一条命令" in err


def test_snapshot_then_card_uses_it(hist, tmp_path, capsys):
    snapshot = tmp_path / ".constellation" / "sky.json"
    output = tmp_path / "constellation.svg"
    assert main(["--history", hist, "--snapshot", str(snapshot), "snapshot"]) == 0
    data = json.loads(snapshot.read_text(encoding="utf-8"))
    assert data["total"] == 16
    assert data["source"] == "zsh_history"

    # 删掉历史文件，卡片应该还能从快照画出来
    assert main(["--snapshot", str(snapshot), "card", "-o", str(output)]) == 0
    svg = output.read_text(encoding="utf-8")
    assert "猎户座" in svg
    assert "git commit" not in svg  # 卡片上只印星座名


def test_snapshot_has_no_raw_arguments(hist, tmp_path):
    snapshot = tmp_path / "sky.json"
    assert main(["--history", hist, "--snapshot", str(snapshot), "snapshot"]) == 0
    text = snapshot.read_text(encoding="utf-8")
    assert "train.py" not in text
    assert "git commit" in text


def test_card_from_history(hist, tmp_path, capsys):
    output = tmp_path / "sky.svg"
    snapshot = tmp_path / "none.json"
    assert main(["--history", hist, "--snapshot", str(snapshot), "card", "-o", str(output)]) == 0
    assert output.exists()
    assert "星图画好了" in capsys.readouterr().out


def test_json_output(hist, tmp_path, capsys):
    assert main(["--history", hist, "--snapshot", str(tmp_path / "none.json"), "json", "--pretty"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["total"] == 16
    assert data["clusters"][0]["key"] == "git"


def test_version(capsys):
    with pytest.raises(SystemExit) as excinfo:
        main(["--version"])
    assert excinfo.value.code == 0
    assert "shell-constellation 0.1.0" in capsys.readouterr().out
