#!/usr/bin/env python3
"""VS Code 1.149 のエディタ性能検証用に、テスト用ファイルを3つ作る。

  python generate_test_files.py [出力先ディレクトリ]   # 省略時は ./perf-testdata

  huge.ts      約20万行の TypeScript。シンタックスハイライトの比較用
  longlines.js 1行が約6,000文字の行を2,000行。GPU レンダリングの比較用
  mixed.md     日本語と英数字が混ざった行。カーソル位置のずれの確認用

VS Code の「大きいファイルの最適化」(editor.largeFileOptimizations) は、
約20MB または約30万行を超えるとハイライトを切る。それより小さく収めてある。
1行は editor.stopRenderingLineAfter の既定 10,000 文字より短くしてある。
"""
import sys
from pathlib import Path

out = Path(sys.argv[1] if len(sys.argv) > 1 else "perf-testdata")
out.mkdir(parents=True, exist_ok=True)

# huge.ts: クラス1つが10行 x 20,000 = 約20万行
with open(out / "huge.ts", "w", encoding="utf-8") as f:
    for i in range(20000):
        f.write(
            f"/** Widget {i} の説明コメント */\n"
            f"export class Widget{i} implements IWidget<number> {{\n"
            f"\tprivate readonly value{i}: number = {i};\n"
            f"\tprivate cache = new Map<string, Array<number>>();\n"
            f"\tcompute(x: number, y?: string): number {{\n"
            f"\t\tconst label = `widget-{i}-${{this.value{i}}}-${{y ?? 'none'}}`;\n"
            f"\t\tif (this.cache.has(label)) {{ return this.cache.get(label)![0]; }}\n"
            f"\t\treturn x * this.value{i} + {i};\n"
            f"\t}}\n"
            f"}}\n"
        )

# longlines.js: 1行に式を詰め込む。ファイルは約12MB
stmt = "".join(
    f"var v{k}=function(a,b){{return a*{k}+b/{k + 1}}};" for k in range(130)
)
with open(out / "longlines.js", "w", encoding="utf-8") as f:
    for n in range(2000):
        f.write(f"// line {n}\n" if n % 100 == 0 else "")
        f.write(stmt.replace("var v", f"var l{n}_") + "\n")

# mixed.md: 日本語 + ASCII の混在行
with open(out / "mixed.md", "w", encoding="utf-8") as f:
    f.write("# 日本語と ASCII の混在テスト\n\n")
    for n in range(50):
        f.write(f"- [ ] 検証{n}: 日本語の文章の途中に English words と code を混ぜる editor.test{n}\n")

for p in sorted(out.iterdir()):
    lines = sum(1 for _ in open(p, encoding="utf-8"))
    longest = max(len(l) for l in open(p, encoding="utf-8"))
    print(f"{p.name:14} {p.stat().st_size / 1e6:6.1f} MB  {lines:>8,} 行  最長 {longest:,} 文字")
