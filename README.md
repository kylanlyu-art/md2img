# md2img — Markdown → PNG

将 Markdown 笔记渲染为极简 PNG 图片。Bear 风格排版，无多余装饰，纯色背景。

## 用法

```bash
md2img input.md              # 输入 .md，输出同名 .png
md2img input.md output.png    # 指定输出路径
md2img input.md output.png --width 720 --theme dark --title "标题"
cat note.md | md2img -o out.png   # 管道输入
```

## 安装

依赖 Python 3.8+：

```bash
pip install markdown playwright
python3 -m playwright install chromium
```

下载 `md2img.py` 和 `template.html` 到同一目录，或放到 PATH 中：

```bash
chmod +x md2img.py
ln -s $(pwd)/md2img.py /usr/local/bin/md2img
```

## 参数

| 参数 | 说明 | 默认 |
|------|------|------|
| `input` | Markdown 文件路径（省略则从 stdin 读取） | — |
| `--output` `-o` | 输出 PNG 路径 | `<input>.png` |
| `--width` | 图片宽度 (px) | 720 |
| `--scale` | Retina 缩放因子 | 2 |
| `--theme` | `light` 或 `dark` | light |
| `--title` | 文档标题，不传则用文件名 | 文件名 |

## 功能

- **极简设计**：纯色背景，无卡片、无阴影、无装饰条
- **双主题**：light / dark
- **自动标题**：以文件名作为图片标题
- **本地图片**：自动 base64 嵌入
- **错误防护**：14 种失败场景有明确处理和提示
- **反模式检测**：Obsidian wikilink、二进制内容、输出覆盖等告警

## 设计原则

- 干净背景 — 你写什么就是什么
- 优质排版 — 系统字体链，1.7 行高
- 比例自然 — 高度由内容决定，自动裁切

## License

MIT
