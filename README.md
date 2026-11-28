<p align="center">
  <img src="constellation.svg" alt="我的 shell 星空" width="760">
</p>

# 🌌 shell-constellation

[![test](https://github.com/AAAAyano206/shell-constellation/actions/workflows/test.yml/badge.svg)](https://github.com/AAAAyano206/shell-constellation/actions/workflows/test.yml)
[![release](https://img.shields.io/github/v/release/AAAAyano206/shell-constellation?label=release&color=ff69b4)](https://github.com/AAAAyano206/shell-constellation/releases)
[![constellation card](https://github.com/AAAAyano206/shell-constellation/actions/workflows/constellation-card.yml/badge.svg)](https://github.com/AAAAyano206/shell-constellation/actions/workflows/constellation-card.yml)

> 把 shell 历史打捞成一片星空。

`shell-constellation` 会读 `~/.zsh_history` / `~/.bash_history`，把命令按用途归成 12 个星座，
用得越多的命令星星越大。终端里能看摘要，也可以画成一张 760×420 的星空卡片放进 README。

```
🌌 shell-constellation · .zsh_history

   从 177 条命令里，打捞起 8 个星座 · 42 颗星

   小马座  misc     ✦✦✦✦✦✦✦✦✦✦✦✦✦✦✦✦  59
   乌鸦座  system   ✦✦✦✦✦✦✦✦✦✦······  36
   大熊座  package  ✦✦✦✦✦···········  20
   小熊座  files    ✦✦✦✦✦···········  18
   天鹅座  network  ✦✦✦✦✦···········  18
   猎户座  git      ✦✦✦✦✦···········  17
   双子座  node     ✦✦··············   6
   天猫座  editor   ✦···············   3

   最亮的星：brew install ×13 · codex ×13 · curl ×11
```

卡片长这样（`constellation card -o constellation.svg`）：

![星座卡片](constellation.svg)

## 安装

```bash
pipx install shell-constellation
# 或者
uv tool install shell-constellation
```

从源码：

```bash
git clone git@github.com:AAAAyano206/shell-constellation.git
cd shell-constellation
python -m venv .venv && . .venv/bin/activate
pip install -e .
```

## 用法

```bash
constellation                 # 看看现在这片星空（默认命令）
constellation snapshot        # 把历史压成快照（只留命令名和次数）
constellation card            # 生成 constellation.svg
constellation card -o sky.svg
constellation json --pretty   # 机器可读的星图
```

常用参数：

| 参数 | 说明 |
| --- | --- |
| `--history PATH` | 指定历史文件，可以写多次（默认 `~/.zsh_history`、`~/.bash_history`） |
| `--limit N` | 最多读多少条命令（默认 20000） |
| `--snapshot PATH` | 快照路径（默认 `.constellation/sky.json`） |
| `--from-history` | 无视快照，重新读历史 |
| `--no-color` | 不要颜色 |

## 隐私

- 快照只保存**命令名和次数**，命令参数不会写进去。
- `constellation` / `constellation show` 直接读历史、不落盘；只有 `constellation snapshot` 会把快照写进 `.constellation/sky.json`。
- 想公开星图时，把快照一起提交就行；也可以 `.gitignore` 掉它，只放卡片。

## 12 个星座

| 星座 | key | 收纳的命令 |
| --- | --- | --- |
| 猎户座 | `git` | git |
| 天琴座 | `python` | python、pip、pytest、conda… |
| 双子座 | `node` | node、npm、pnpm、yarn |
| 仙后座 | `docker` | docker、docker-compose、kubectl… |
| 小熊座 | `files` | ls、cd、cat、rm、cp、mv… |
| 天猫座 | `editor` | vim、nvim、code、nano… |
| 天鹅座 | `network` | curl、wget、ssh、ping… |
| 大熊座 | `package` | brew、apt、cargo、make… |
| 御夫座 | `rust` | rustc、cargo 系 |
| 天鹰座 | `go` | go 系 |
| 乌鸦座 | `system` | echo、export、source、clear… |
| 小马座 | `misc` | 剩下的都在这儿 |

多词命令会保留两级，例如 `git commit`、`brew install`；`sudo`、`env`、`nohup` 之类的前缀会被剥掉。
粘贴多行代码时留下的碎片（`\`、`-c`、`` ``` `` 开头的行、带 `@` 或文件后缀的片段）会先被过滤掉。

## 每天自动更新卡片

`.github/workflows/constellation-card.yml` 会在 push、每天 09:00（北京时间）和手动触发时，
用仓库里提交的 `.constellation/sky.json` 重新画一张卡；有变化就由 bot 提交 `constellation.svg`。

> 快照来自本机历史，所以更新星空的做法是：本地 `constellation snapshot` → 提交 `.constellation/sky.json`。
> CI 不读历史，只负责把快照画成卡片。

## 发版

1. 改 `pyproject.toml` 和包里 `__init__.py` 的版本号，在 `CHANGELOG.md` 顶部补一段 `## v0.2.0`
2. `git tag -a v0.2.0 -m "v0.2.0" && git push origin v0.2.0`
3. `release` 工作流会自动跑测试、构建 wheel/sdist，并按 CHANGELOG 生成中文 Release

要重发已有版本，就在 Actions 里手动跑 `release`、填上 tag——会更新那次 Release 的说明和附件。

## 开发

```
constellation/
  history.py   读 ~/.zsh_history、~/.bash_history
  core.py      命令 → 星座 / 星星
  sky.py       星图布局 + 快照读写
  card.py      SVG 星空卡片
  render.py    终端摘要
  cli.py       命令行
tests/         pytest
```

```bash
pip install -e .
pip install pytest
pytest -q
```

## License

MIT
