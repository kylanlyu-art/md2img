#!/usr/bin/env python3
"""md2img — Markdown → PNG, clean and minimal.

Usage:
    md2img input.md [output.png] [--width 720] [--scale 2] [--theme light|dark] [--title "My Title"]
    cat input.md | md2img -o output.png [--width 720]

If no output path is given, saves to <input_stem>.png alongside the input.
The title defaults to the markdown file's name (without extension).
Use --title to override.
"""

import argparse, base64, html, mimetypes, os, re, sys
from pathlib import Path

import markdown
from playwright.sync_api import sync_playwright, Error as PlaywrightError

SKILL_DIR = Path(__file__).resolve().parent
TEMPLATE   = SKILL_DIR / "template.html"

MAX_BASE64_MB = 10  # warn if total embedded images exceed this


# ── helpers ────────────────────────────────────────────────────────────────

def md_to_html(text: str) -> str:
    if not text.strip():
        print("warning: empty markdown input — output will be blank", file=sys.stderr)
        return ""
    # Warn if the input contains unsupported Obsidian wikilinks
    wiki_links = re.findall(r"\[\[.+?\]\]", text)
    if wiki_links:
        print(f"  warning: markdown contains {len(wiki_links)} Obsidian wikilink(s) — "
              f"these will not render (use standard markdown links instead)", file=sys.stderr)
    # Warn if content looks like a non-markdown binary reference
    if re.search(r"[\x00-\x08\x0e-\x1f]", text):
        print("  warning: input appears to contain binary data — output may be garbled",
              file=sys.stderr)
    return markdown.markdown(text, extensions=[
        "tables", "fenced_code", "codehilite", "nl2br",
        "sane_lists", "smarty", "attr_list", "md_in_html",
    ], extension_configs={
        "codehilite": {"css_class": "codehilite", "guess_lang": True, "linenums": False},
    }, output_format="html5")


def embed_local_images(html: str, base_dir: Path) -> str:
    total_embedded = 0
    max_bytes = MAX_BASE64_MB * 1024 * 1024

    def _sub(m):
        nonlocal total_embedded
        src = m.group(1)
        if src.startswith(("http://", "https://", "data:")):
            return m.group(0)
        img_path = (base_dir / src).resolve()
        if not img_path.exists():
            print(f"  warning: image not found, skipping: {img_path}", file=sys.stderr)
            return m.group(0)
        mime, _ = mimetypes.guess_type(str(img_path))
        if not mime or not mime.startswith("image/"):
            print(f"  warning: unsupported image format, skipping: {img_path}", file=sys.stderr)
            return m.group(0)
        with open(img_path, "rb") as f:
            data = f.read()
        if len(data) > max_bytes:
            print(f"  warning: image exceeds {MAX_BASE64_MB}MB, skipping: {img_path}", file=sys.stderr)
            return m.group(0)
        total_embedded += len(data)
        return f'src="data:{mime};base64,{base64.b64encode(data).decode()}"'

    result = re.sub(r'src="([^"]+)"', _sub, html)
    if total_embedded > max_bytes:
        emb_mb = total_embedded / 1024 / 1024
        print(f"  warning: embedded images total {emb_mb:.1f}MB — output file may be large", file=sys.stderr)
    return result


def build_html(body: str, theme: str, title: str = "") -> str:
    try:
        tpl = TEMPLATE.read_text(encoding="utf-8")
    except FileNotFoundError:
        print(f"error: template not found: {TEMPLATE}", file=sys.stderr)
        sys.exit(1)
    title_html = ""
    if title:
        safe_title = html.escape(title)
        title_html = f'<div class="doc-title">{safe_title}</div>'
    tpl = tpl.replace("{{TITLE}}", title_html)
    tpl = tpl.replace("{{THEME}}", theme).replace("{{CONTENT}}", body)
    return tpl


def render_png(html: str, out: Path, width: int, scale: int):
    try:
        out.parent.mkdir(parents=True, exist_ok=True)
    except PermissionError:
        print(f"error: cannot create output directory: {out.parent}", file=sys.stderr)
        sys.exit(1)

    try:
        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(headless=True)
            except PlaywrightError as e:
                if "Executable doesn't exist" in str(e) or "playwright install" in str(e).lower():
                    print("error: chromium browser not found.", file=sys.stderr)
                    print("  Run: python3 -m playwright install chromium", file=sys.stderr)
                else:
                    print(f"error: failed to launch browser: {e}", file=sys.stderr)
                sys.exit(1)

            try:
                page = browser.new_page(viewport={"width": width, "height": 600},
                                        device_scale_factor=scale)
                page.set_content(html, wait_until="networkidle")
                page.wait_for_timeout(400)
                h = page.evaluate("document.body.scrollHeight")
                page.set_viewport_size({"width": width, "height": h})
                page.wait_for_timeout(200)
                page.screenshot(path=str(out), full_page=True, type="png")
            except PlaywrightError as e:
                print(f"error: rendering failed: {e}", file=sys.stderr)
                sys.exit(1)
            finally:
                browser.close()
    except KeyboardInterrupt:
        print("\ncancelled", file=sys.stderr)
        sys.exit(130)

    # Verify output was written
    if not out.exists() or out.stat().st_size == 0:
        print(f"error: output file was not created: {out}", file=sys.stderr)
        sys.exit(1)


# ── CLI ────────────────────────────────────────────────────────────────────

def main():
    p = argparse.ArgumentParser(description="md2img — Markdown to PNG")
    p.add_argument("input", nargs="?", help="Markdown file (omit for stdin)")
    p.add_argument("output", nargs="?", help="Output PNG path")
    p.add_argument("--width", type=int, default=720, help="Image width in px (default: 720)")
    p.add_argument("--scale", type=int, default=2, help="Retina scale (default: 2)")
    p.add_argument("--theme", choices=["light", "dark"], default="light")
    p.add_argument("--title", help="Document title (default: use filename without .md)")
    p.add_argument("-o", "--output", dest="output_flag", help="Alias for output")
    args = p.parse_args()

    out_path = args.output or args.output_flag

    # Read input
    if args.input:
        src = Path(args.input).resolve()
        if not src.exists():
            print(f"error: file not found: {src}", file=sys.stderr)
            sys.exit(1)
        try:
            md_text = src.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            print(f"error: file is not valid UTF-8 text: {src}", file=sys.stderr)
            sys.exit(1)
        except PermissionError:
            print(f"error: permission denied reading: {src}", file=sys.stderr)
            sys.exit(1)
        base_dir = src.parent
        if not out_path:
            out_path = src.parent / f"{src.stem}.png"
    else:
        md_text = sys.stdin.read()
        base_dir = Path.cwd()
        if not out_path:
            print("error: --output (-o) required when reading from stdin", file=sys.stderr)
            sys.exit(1)

    # Title: --title explicit > file stem (note title) > empty
    title = args.title
    content_text = md_text
    if not title and args.input:
        src = Path(args.input).resolve()
        title = src.stem
    else:
        title = title or ""

    # Convert
    body = md_to_html(content_text)
    body = embed_local_images(body, base_dir)
    html = build_html(body, args.theme, title=title)

    # Render
    out = Path(out_path).resolve()
    if out.exists():
        print(f"  warning: output file already exists, will be overwritten: {out.name}",
              file=sys.stderr)
    render_png(html, out, args.width, args.scale)
    print(f"SAVE_PATH: {out}")


if __name__ == "__main__":
    main()
