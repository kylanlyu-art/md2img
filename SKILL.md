---
id: md2img
name: md2img
version: 1.3.0
description: 将 Markdown 笔记渲染为极简 PNG 图片，以文件名作为标题。支持 light/dark 双主题，本地图片自动嵌入，支持来自 Obsidian 或其他编辑器的笔记。
trigger: 当用户说"笔记转图片"、"markdown 转图片"、"转成 png"、"导出为图片"、或"做成卡片"时加载
---

# md2img — Markdown to PNG

## 环境依赖

- Python 3.8+
- `markdown` (pip)
- `playwright` (pip) + chromium（已安装）

## 文件位置

- 脚本: `~/.hermes/skills/md2img/md2img.py`
- 模板: `~/.hermes/skills/md2img/template.html`
- 全局命令: `/usr/local/bin/md2img`

## 用法

```bash
# ① 最简方式 — 输入 .md，以文件名作为标题，输出同名 .png
md2img input.md

# ② 指定输出路径
md2img input.md output.png

# ③ 自定义宽度、主题、标题
md2img input.md output.png --width 720 --theme dark --title "我的标题"

# ④ 管道输入（来自 echo、cat、Obsidian 等）
cat note.md | md2img -o ~/Desktop/note.png
```

## 参数

| 参数 | 说明 | 默认 |
|------|------|------|
| `input` | Markdown 文件路径（省略则从 stdin 读取） | — |
| `--output` `-o` | 输出 PNG 路径（stdin 模式必填） | `<input>.png` |
| `--width` | 图片宽度 (px) | 720 |
| `--scale` | Retina 缩放因子 | 2 |
| `--theme` | `light` 或 `dark` | light |
| `--title` | 文档标题，不传则用文件名（不含 `.md`） | 文件名 |

## 失败模式

| 场景 | 表现 | 解决 |
|------|------|------|
| 输入文件不存在 | `error: file not found: <path>`，exit 1 | 检查路径 |
| 输入文件编码不是 UTF-8 | `error: file is not valid UTF-8`，exit 1 | 确认文件编码 |
| 输入文件无读取权限 | `error: permission denied`，exit 1 | `chmod` 或检查文件权限 |
| 输入为空文件 | 输出空白图片，stderr 告警 | 正常——空白即空白 |
| stdin 模式未给 `-o` | `error: --output (-o) required`，exit 1 | 补上输出路径 |
| Chromium 未安装 | `error: chromium browser not found` + 安装指引 | 运行 `python3 -m playwright install chromium` |
| Playwright 渲染超时/异常 | `error: rendering failed: <原因>`，exit 1 | 检查 html 模板或 playwright 版本 |
| 输出目录不可写 | `error: cannot create output directory`，exit 1 | 检查目录权限 |
| 输出文件未生成 | `error: output file was not created`，exit 1 | 检查磁盘空间和输出路径 |
| 本地图片不存在 | 跳过该图片，stderr 告警 | 检查 markdown 中图片路径 |
| 图片格式不支持 | 跳过该图片，stderr 告警 | 仅支持常见图片格式 |
| 单张图片 > 10MB | 跳过该图片，stderr 告警 | 压缩图片再试 |
| 内嵌图片总量过大 | 告警但继续执行 | 输出文件可能很大 |
| 用户取消 (Ctrl+C) | 干净退出，exit 130 | — |

## 反例与黑名单

| 反模式 | 为什么 |
|--------|--------|
| **不要传非 markdown 文件**（.docx/.pdf/.jpg） | 解析器会报编码错误或输出乱码 |
| **不要在 `--title` 里放 HTML/JS 代码** | 标题经过 html.escape 处理会被转义，不会按你想的渲染 |
| **不要用 `[[Obsidian wikilinks]]`** | 标准 markdown 解析器不支持，直接显示原文 |
| **不要用极窄宽度**（`--width < 400`） | 排版会严重变形，文字溢出 |
| **不要指望透明背景** | 始终是纯色（light=白，dark=深灰） |
| **不要覆盖输出文件而不确认** | 工具会静默覆盖已有文件（stderr 有告警但无交互确认） |
| **不要在 markdown 中引用移动后/删除的本地图片** | 图片会静默跳过（stderr 有告警），但不会中断流程 |
| **不要依赖 `workdir=` 参数处理中文路径** | Hermes 环境限制，请用 `cd 目录 && md2img` 模式 |

## 设计原则

- **干净背景** — 纯色背景，无卡片、无阴影、无装饰条
- **优质排版** — 系统字体链，1.7 行高，舒适阅读
- **内容优先** — 你写什么就是什么
- **比例自然** — 图片高度由内容决定，自动裁切
- **标题来自文件名** — 笔记在 Obsidian 里的标题就是文件名，直接作为图片标题

## 注意事项

- 中文路径：用 `cd dir && md2img` 模式而非 Hermes 的 workdir 参数（环境限制）
- 图片会嵌入 base64，超大图片可能导致输出文件膨胀
