#!/usr/bin/env bash
# 手順書のパート 8：モジュール型の instructions（.copilot/instructions/*.instructions.md）を足して push する。
# 環境変数: DOTFILES_REPO（既定 dotfiles-demo）/ DOTFILES_DIR（既定 ~/<リポジトリ名>）
set -euo pipefail

NAME="${DOTFILES_REPO:-dotfiles-demo}"
DIR="${DOTFILES_DIR:-$HOME/$NAME}"
FILE="$DIR/.copilot/instructions/canary.instructions.md"

[ -d "$DIR/.copilot" ] || { echo "$DIR/.copilot がありません。先に create-dotfiles-repo.sh を実行してください" >&2; exit 1; }
if [ -e "$FILE" ]; then
  echo "すでにあります。戻すなら ./reset-dotfiles-demo.sh" >&2
  exit 1
fi

mkdir -p "$(dirname "$FILE")"
printf '%s\n' '---' 'applyTo: "**"' '---' '' '回答の最後の行に「（instructions: canary）」と書く。' > "$FILE"
cd "$DIR"
git add .copilot/instructions/canary.instructions.md
git commit -q -m "chore: add canary instructions

Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>"
git push
echo "--- push しました。新しいセッションで、返答の最後に「（instructions: canary）」が付くかを見てください ---"
