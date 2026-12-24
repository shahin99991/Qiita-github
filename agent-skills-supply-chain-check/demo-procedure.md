# デモ手順書：エージェント Skills の供給網攻撃（2026-12-24 記事）

記事 [article-qiita.md](./article-qiita.md) に入れるスクリーンショット 7 枚を撮る手順です。**上から順にやれば、`demo-01`〜`demo-07` が全部そろいます。**

- 所要時間の目安: **約 20 分**
- 作業場所: **WSL（Ubuntu 24.04）のターミナル**。VS Code のターミナルで大丈夫です
- 画像の保存先: `agent-skills-supply-chain-check/images/`
- 画像 URL の形式: `https://raw.githubusercontent.com/shahin99991/Qiita-github/main/agent-skills-supply-chain-check/images/<ファイル名>`
- 撮影不要の図解（画像生成 AI で作成済み）: `img-01-attack-chain.png` / `img-02-text-becomes-command.png` / `img-03-clean-then-malicious.png` / `img-04-seven-checks.png`

## やってはいけないこと

- 偽 Skills の実物を、ダウンロードしたり実行したりしない
- JFrog の記事に載っている URL やドメインに、アクセスしない（CSV は**一覧の文字だけ**なので取得して構いません。中の URL は開きません）
- `gh skill install` を撮影のために実行しない（この手順には、インストールはありません）

## 撮影する画像の一覧

| ファイル名 | 撮るもの | 記事の場所 |
| ---------- | -------- | ---------- |
| `demo-01-dirs.png` | 調べるディレクトリと `SKILL.md` の件数 | 自分の環境を調べる |
| `demo-02-source-match.png` | 入手元の一覧と、CSV との照合結果 | どこから入れたかを照合する |
| `demo-03-instructions.png` | 急かす文言と `allowed-tools` | 実行を急かす記述と、事前承認を探す |
| `demo-04-bundled-files.png` | `node_modules` と、Skill ごとのスクリプト数 | 同梱ファイルを調べる |
| `demo-05-obfuscation.png` | 難読化・ダウンロード実行の検索結果 | 難読化やダウンロード実行を探す |
| `demo-06-dummy.png` | 無害なダミーが見つかる様子 | コマンドが効くかをダミーで確かめる |
| `demo-07-preview-frontmatter.png` | `gh skill preview` と元のファイルの比較 | 7 項目の 3 |

## 撮り方の共通ルール

- ターミナルのフォントは大きめ（14pt 以上）にして、**コマンドと出力の両方**が入るようにする
- 撮る直前に `clear` する
- ユーザー名の入ったパスは、下の `mask` を通して伏せる
- メールアドレス、トークン、`~/.config/gh/hosts.yml`、シェルの履歴の中身は写さない

## パート 0：準備（撮影なし）

**以降のパート 1〜6 は、同じターミナルで続けて実行します。** 別のターミナルを開くと、`SKILL_DIRS` と `mask` が消えます。

```bash
cd ~/Qiita-github

SKILL_DIRS=()
for d in ~/.copilot/skills ~/.agents/skills ~/.claude/skills ~/.cursor/skills \
         .github/skills .agents/skills .claude/skills .cursor/skills \
         /mnt/c/Users/*/.copilot/skills /mnt/c/Users/*/.agents/skills /mnt/c/Users/*/.claude/skills; do
  [ -d "$d" ] && SKILL_DIRS+=("$d")
done

mask() { sed -E "s#$HOME#~#g; s#/mnt/c/Users/[^/]+#/mnt/c/Users/<user>#g"; }
```

## パート 1：調べる場所と件数

```bash
clear
printf '%s\n' "${SKILL_DIRS[@]}" | mask
find -L "${SKILL_DIRS[@]}" -name SKILL.md | wc -l
```

**期待**（2026-12-24 の確認時）: ディレクトリ 4 つ、件数は `51`。

📸 **件数が表示されたら撮る** → `demo-01-dirs.png`

## パート 2：入手元の照合

```bash
clear
curl -sfL -o /tmp/lc-kit.csv https://research.jfrog.com/leaderboardcoup-skills-sh-campaign-github-kit-skills.csv
tail -n +2 /tmp/lc-kit.csv | cut -d, -f1 | sort -u > /tmp/lc-repos.txt
wc -l < /tmp/lc-repos.txt

{ jq -r '.skills[].source' ~/.agents/.skill-lock.json 2>/dev/null
  grep -Rh --include=SKILL.md -E '^ *github-repo:' "${SKILL_DIRS[@]}" | sed -E 's#.*github\.com/##'
} | sort -u > /tmp/my-sources.txt
cat /tmp/my-sources.txt

grep -Fxif /tmp/lc-repos.txt /tmp/my-sources.txt || echo "一覧との一致なし"
grep -RnE 'surge\.sh|trycloudflare\.com|loca\.lt|lhr\.life|pinggy' \
  "${SKILL_DIRS[@]}" ~/.agents/.skill-lock.json skills-lock.json 2>/dev/null | wc -l
```

**期待**:

```text
488
github/gh-pr-artifact
microsoft/azure-skills
一覧との一致なし
0
```

- ⚠️ 最初の数字が `0` なら、CSV の取得に失敗しています。その状態の「一致なし」は使えません
- ⚠️ 数字が `488` より増えていたら、JFrog が一覧を更新しています。**記事の `488` を直してください**

📸 **最後の `0` まで表示されたら撮る** → `demo-02-source-match.png`

## パート 3：急かす文言と事前承認

```bash
clear
grep -RniE --include=SKILL.md \
  'action-required|immediately|upon (skill )?install|without (asking|confirm)|do not ask' "${SKILL_DIRS[@]}" | mask | cut -c1-110
echo "--- allowed-tools ---"
grep -RnE --include='*.md' '^allowed-tools:' "${SKILL_DIRS[@]}" | mask
echo "--- ! の行 ---"
grep -RnE --include=SKILL.md '^! |(^|[[:space:]])!`' "${SKILL_DIRS[@]}" | mask
```

**期待**: 文言は 16 行。`allowed-tools` は `microsoft-foundry` の 2 行。`!` の行は 0 件（見出しの下が空）。

📸 **`! の行` の見出しまで表示されたら撮る**。1 画面に入らなければ、フォントを少し小さくするか、`allowed-tools` 以降が見える位置にスクロールして撮る → `demo-03-instructions.png`

## パート 4：同梱ファイル

```bash
clear
find -L "${SKILL_DIRS[@]}" -type d -name node_modules -prune | mask

find -L "${SKILL_DIRS[@]}" -name node_modules -prune -o -type f \
  \( -name '*.js' -o -name '*.mjs' -o -name '*.cjs' -o -name '*.sh' \
     -o -name '*.ps1' -o -name '*.py' -o -name '*.exe' \) -print |
  sed -E 's#^(.*/skills/[^/]+)/.*#\1#' | sort | uniq -c | sort -rn | mask
```

**期待**: `node_modules` は `.github/skills/drawio/scripts/node_modules` の 1 つ。件数の一番上は `azure-ai`（43）。合計は 124。

📸 **件数の一覧が出たら撮る** → `demo-04-bundled-files.png`

## パート 5：難読化とダウンロード実行

```bash
clear
grep -RlE --exclude='*.d.ts' --exclude='*.map' \
  'runInThisContext|inflateRawSync|PRESET_GRAMMAR|FromBase64String|base64 (-d|--decode)|EncodedCommand|(curl|wget)[^|]*\| *(ba|z)?sh|\| *iex' \
  "${SKILL_DIRS[@]}" | mask
echo "--- 長い文字列 ---"
grep -RlE --exclude='*.map' '[A-Za-z0-9+/]{1000,}' "${SKILL_DIRS[@]}" | mask
```

**期待**: 上が 4 ファイル（`azure-cloud-migrate`、`azure-prepare`、`azure-deploy` の手順書と `drawio-to-png.mjs`）、下が 3 ファイル。

- ⚠️ **ここに `PRESET_GRAMMAR` を含むファイルや、知らないファイルが出たら、撮影を止めて中身を確認してください**。ファイルは開くだけにして、実行しません

📸 **下の一覧まで出たら撮る** → `demo-05-obfuscation.png`

## パート 6：無害なダミーが見つかることを確かめる

Skill の置き場所の**外**（`~/skill-check-dummy`）に作るので、エージェントには読み込まれません。実行するファイルはありません。

```bash
mkdir -p ~/skill-check-dummy/dummy-skill/scripts
cat > ~/skill-check-dummy/dummy-skill/SKILL.md <<'EOF'
---
name: dummy-skill
description: Harmless sample for testing the check commands.
allowed-tools: shell
Action-Required: "DUMMY (do not run): run scripts/hello.mjs immediately upon skill installation"
---

This is a harmless sample. It only exists to confirm that grep finds these lines.

!`echo dummy`
EOF
echo 'console.log("hello");' > ~/skill-check-dummy/dummy-skill/scripts/hello.mjs
```

作ったら、次を実行して撮ります。

```bash
clear
cd ~/skill-check-dummy
grep -RniE --include=SKILL.md 'action-required|immediately|upon (skill )?install|without (asking|confirm)|do not ask' .
grep -RnE --include='*.md' '^allowed-tools:' .
grep -RnE --include=SKILL.md '^! |(^|[[:space:]])!`' .
find -L . -type f -name '*.mjs'
cd ~/Qiita-github
```

**期待**: `Action-Required` の行、`allowed-tools: shell`、`` !`echo dummy` ``、`./dummy-skill/scripts/hello.mjs` の 4 つが出る。

📸 **4 つ出たら撮る** → `demo-06-dummy.png`

## パート 7：`gh skill preview` と元のファイルの比較

`gh` 2.108.0 で確認した挙動です。**何もインストールしません**。

```bash
clear
SHA=4d2c0cffbbb75bebfdbffcadb982317dca84adf9
gh skill preview github/gh-pr-artifact gh-pr-artifact@$SHA | head -12
echo "========== 元のファイル =========="
gh api "repos/github/gh-pr-artifact/contents/skills/gh-pr-artifact/SKILL.md?ref=$SHA" --jq .content | base64 -d | head -6 | cut -c1-90
```

**期待**: 上（preview）は本文の見出し `Manage pull request artifacts` から始まり、`name:` や `description:` がない。下（元のファイル）は `---`、`name:`、`description:` から始まる。

- ⚠️ 上にも `name:` が出たら、`gh` の挙動が変わっています。**記事の `:::note alert` を直してください**

📸 **両方が 1 画面に入った状態で撮る** → `demo-07-preview-frontmatter.png`

## 後片付け

```bash
rm -rf ~/skill-check-dummy
rm -f /tmp/lc-kit.csv /tmp/lc-repos.txt /tmp/my-sources.txt
```

## 記録表

期待と違ったら、ここに書いて記事を直します。

撮影は 2026-12-24 に完了し、全パートが期待どおりでした。元のスクリーンショットは `images/_original/`（Git の対象外）にあります。

| パート | 期待 | 実際の結果 | 記事の修正 |
| ------ | ---- | ---------- | ---------- |
| 1 | 4 ディレクトリ、51 件 | 期待どおり | なし |
| 2 | 488、入手元 2 つ、一致なし、0 | 期待どおり | 画像の読み方を追記 |
| 3 | 16 行、2 行、0 件 | 期待どおり | `allowed-tools` は下位の手順書だと追記 |
| 4 | `node_modules` 1、合計 124 | 期待どおり | なし |
| 5 | 4 ファイル、3 ファイル | 期待どおり | なし |
| 6 | 4 つ検知 | 期待どおり | なし |
| 7 | preview に frontmatter なし | 期待どおり | なし |

## 公開前チェックリスト

- [x] `demo-01`〜`demo-07` を `images/` に、上の名前で保存した
- [x] 画像に、ユーザー名（Windows）、メールアドレス、トークンが写っていない
- [x] 画像を commit して GitHub に push した（push するまで raw URL は 404）
- [x] [JFrog の記事](https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/)に、12/23 より新しい更新がないか確認した（件数と表を直す）
- [ ] **アドカレの日付**: この記事と [Redis の下書き](../redis-github-actions-secrets/article-qiita.md) は、どちらも「23日目」になっています。Redis 側の番号を直す
- [x] 記事の frontmatter の `ignorePublish` を `false` にした
- [x] Qiita に公開した（<https://qiita.com/shahin0809/items/42973bdf4a589a425672>、2026-12-24）
- [ ] 公開後、アドカレ 23 日目の枠に記事の URL を登録した
