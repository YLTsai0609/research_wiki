#!/usr/bin/env python3
"""
parse_arxiv.py - Extract figures from a saved ar5iv HTML file.

Usage:
    python scripts/parse_arxiv.py <html_file_path> <arxiv_id>

Example:
    python scripts/parse_arxiv.py raw/papers/2022_pinnerformer/paper.html 2205.04507

Outputs:
    - images/fig01.png, fig02.png, ... (downloaded from ar5iv)
    - figures.json (index of all figures with captions)
"""

import html.parser
import urllib.request
import urllib.error
import json
import os
import sys
import re

AR5IV_BASE = "https://ar5iv.labs.arxiv.org"


class FigureExtractor(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.figures = []
        self._depth = 0        # nesting depth inside <figure>
        self._current = None
        self._in_caption = False
        self._caption_parts = []

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        if tag == "figure":
            self._depth += 1
            if self._depth == 1:
                self._current = {"src": None, "caption": ""}
        elif tag == "img" and self._depth >= 1 and self._current:
            src = attrs_dict.get("src", "")
            if src and not self._current["src"]:
                self._current["src"] = src
        elif tag == "figcaption" and self._depth == 1:
            self._in_caption = True
            self._caption_parts = []

    def handle_endtag(self, tag):
        if tag == "figure" and self._depth > 0:
            self._depth -= 1
            if self._depth == 0 and self._current:
                if self._current["src"]:
                    self.figures.append(self._current)
                self._current = None
        elif tag == "figcaption":
            if self._current is not None:
                raw = "".join(self._caption_parts)
                self._current["caption"] = re.sub(r"\s+", " ", raw).strip()
            self._in_caption = False

    def handle_data(self, data):
        if self._in_caption:
            self._caption_parts.append(data)


def resolve_url(src, arxiv_id):
    if src.startswith("http://") or src.startswith("https://"):
        return src
    if src.startswith("/"):
        return AR5IV_BASE + src
    return f"{AR5IV_BASE}/html/{arxiv_id}/assets/{src}"


def download(url, dest_path):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        with open(dest_path, "wb") as f:
            f.write(resp.read())


def main():
    if len(sys.argv) < 3:
        print("Usage: python parse_arxiv.py <html_file> <arxiv_id>", file=sys.stderr)
        sys.exit(1)

    html_path = sys.argv[1]
    arxiv_id = sys.argv[2]

    paper_dir = os.path.dirname(os.path.abspath(html_path))
    images_dir = os.path.join(paper_dir, "images")
    os.makedirs(images_dir, exist_ok=True)

    with open(html_path, encoding="utf-8", errors="replace") as f:
        content = f.read()

    parser = FigureExtractor()
    parser.feed(content)

    manifest = []
    saved = 0

    for i, fig in enumerate(parser.figures, 1):
        src = fig["src"]
        url = resolve_url(src, arxiv_id)

        ext_match = re.search(r"\.(png|jpg|jpeg|svg|gif|webp)(\?.*)?$", url, re.I)
        ext = ext_match.group(1).lower() if ext_match else "png"
        filename = f"fig{i:02d}.{ext}"
        dest = os.path.join(images_dir, filename)

        try:
            download(url, dest)
            caption_preview = fig["caption"][:70] + ("..." if len(fig["caption"]) > 70 else "")
            print(f"  [{i:02d}] {filename}  {caption_preview}")
            manifest.append({
                "index": i,
                "file": filename,
                "caption": fig["caption"],
            })
            saved += 1
        except (urllib.error.URLError, OSError) as e:
            print(f"  [{i:02d}] WARN: failed {url}: {e}", file=sys.stderr)

    manifest_path = os.path.join(paper_dir, "figures.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    print(f"\nSaved {saved}/{len(parser.figures)} figures → {images_dir}/")
    print(f"Manifest → {manifest_path}")


if __name__ == "__main__":
    main()
