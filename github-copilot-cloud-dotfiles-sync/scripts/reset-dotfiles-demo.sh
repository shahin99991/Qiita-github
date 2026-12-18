#!/usr/bin/env bash
# dotfiles リポジトリを、最初のコミット（サンプルそのまま）に戻して force push する。
# パート 6・8 の変更を消して、デモをやり直したいときに使う。
# 環境変数: DOTFILES_REPO（既定 dotfiles-demo）/ DOTFILES_DIR（既定 ~/<リポジトリ名>）
set -euo pipefail

NAME="${DOTFILES_REPO:-dotfiles-demo}"
DIR="${DOTFILES_DIR:-$HOME/$NAME}"

[ -d "$DIR/.git" ] || { echo "$DIR がありません" >&2; exit 1; }
cd "$DIR"

first="$(git rev-list --max-parents=0 HEAD | tail -1)"
git reset -q --hard "$first"
git clean -fdq
git push --force-with-lease
echo "--- $first に戻して push しました ---"
git log --oneline
cat <<'EOF'

リポジトリそのものを消すとき（デモが全部終わったあと）:
  1. 先に、Copilot in the cloud / Codespaces の設定の dotfiles を、元の状態に戻す
  2. gh auth refresh -h github.com -s delete_repo     # 削除の権限（ブラウザでの確認が要る）
  3. gh repo delete <owner>/<リポジトリ名> --yes
  （または、GitHub のリポジトリ設定の Danger Zone から削除）
EOF
