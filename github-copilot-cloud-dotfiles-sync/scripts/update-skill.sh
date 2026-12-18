#!/usr/bin/env bash
# 手順書のパート 6：dotfiles の skill に1行足して push する（更新が届くタイミングを確かめる）。
# 環境変数: DOTFILES_REPO（既定 dotfiles-demo）/ DOTFILES_DIR（既定 ~/<リポジトリ名>）
set -euo pipefail

NAME="${DOTFILES_REPO:-dotfiles-demo}"
DIR="${DOTFILES_DIR:-$HOME/$NAME}"
SKILL="$DIR/.copilot/skills/repo-tour/SKILL.md"
LINE='5. 最後に「（updated）」と書く'

[ -f "$SKILL" ] || { echo "$SKILL がありません。先に create-dotfiles-repo.sh を実行してください" >&2; exit 1; }
if grep -qF "$LINE" "$SKILL"; then
  echo "すでに追記済みです。戻すなら ./reset-dotfiles-demo.sh" >&2
  exit 1
fi

echo "$LINE" >> "$SKILL"
cd "$DIR"
git add .copilot/skills/repo-tour/SKILL.md
git commit -q -m "chore: update repo-tour skill

Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>"
git push
echo "--- push しました。skill の最後に「（updated）」を書かせる1行が増えています ---"
