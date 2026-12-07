#!/usr/bin/env python3
"""article-qiita.md から、VS Code の Markdown プレビュー用の article-preview.md を作る。

- 画像の raw.githubusercontent.com の URL を、ローカルの ./images/ に置き換える（push 前でも画像が見える）
- Qiita の :::note ブロックを引用ブロックに変える
- frontmatter を、先頭の折りたたみに移す
- 記事で参照している画像のファイルが存在するかを確認する

使い方: python3 make-preview.py
"""
import re
from pathlib import Path

here = Path(__file__).parent
src = (here / "article-qiita.md").read_text(encoding="utf-8")

raw = "https://raw.githubusercontent.com/shahin99991/Qiita-github/main/canvas-chat-wrong-ui/images/"

front = ""
m = re.match(r"---\n(.*?)\n---\n", src, re.S)
if m:
    front = m.group(1)
    src = src[m.end():]

used = re.findall(re.escape(raw) + r"([^)\s]+)", src)
src = src.replace(raw, "./images/")


def note(match: re.Match) -> str:
    kind = (match.group(1) or "").strip()
    icon = {"warn": "⚠️", "alert": "🚨", "info": "ℹ️"}.get(kind, "📝")
    body = match.group(2).strip("\n").splitlines()
    lines = [f"> {icon} **note**"] + [f"> {line}" if line else ">" for line in body]
    return "\n".join(lines) + "\n"


src = re.sub(r"^:::note ?(\w*)\n(.*?)\n:::\n", note, src, flags=re.S | re.M)

header = (
    "> **プレビュー用ファイル（自動生成）**: `article-qiita.md` から `make-preview.py` で作っています。"
    "直接は編集せず、`article-qiita.md` を直して、`python3 make-preview.py` を実行し直してください。\n"
    "> 画像は `./images/` のローカルファイルを参照しているので、GitHub に push する前でも表示されます。\n\n"
    f"<details><summary>Qiita の frontmatter</summary>\n\n```yaml\n{front}\n```\n\n</details>\n\n"
)

out = here / "article-preview.md"
out.write_text(header + src, encoding="utf-8")
print(f"wrote {out} ({len(src)} chars)")

missing = [f for f in used if not (here / "images" / f).exists()]
print(f"images used: {len(used)} (unique {len(set(used))}), missing: {missing or 'none'}")
