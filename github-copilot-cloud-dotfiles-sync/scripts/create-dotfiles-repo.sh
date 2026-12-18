#!/usr/bin/env bash
# dotfiles-sample から、private の dotfiles リポジトリを作って push する（手順書のパート 1）。
#   ./create-dotfiles-repo.sh            作成して push
#   ./create-dotfiles-repo.sh --dry-run  一時ディレクトリで、コミットまでを試す（リモートは作らない）
# 環境変数: DOTFILES_OWNER（既定 srohoman-bot）/ DOTFILES_REPO（既定 dotfiles-demo）/ DOTFILES_DIR（既定 ~/<リポジトリ名>）
set -euo pipefail

OWNER="${DOTFILES_OWNER:-srohoman-bot}"
NAME="${DOTFILES_REPO:-dotfiles-demo}"
SAMPLE="$(cd "$(dirname "$0")/../dotfiles-sample" && pwd)"
DRY_RUN=0
[ "${1:-}" = "--dry-run" ] && DRY_RUN=1

# サンプルに、想定外のファイル（CLI が書き出した設定・ログ・セッションなど）が混ざっていたら止める
unexpected="$(cd "$SAMPLE" && find . \( -type f -o -type l \) \
  ! -path './README.md' \
  ! -path './.copilot/copilot-instructions.md' \
  ! -path './.copilot/skills/*/SKILL.md' \
  ! -path './.copilot/agents/*.agent.md' | sort)"
if [ -n "$unexpected" ]; then
  echo "dotfiles-sample に、想定外のファイルがあります。push しません：" >&2
  echo "$unexpected" >&2
  exit 1
fi

if [ "$DRY_RUN" = 1 ]; then
  DIR="$(mktemp -d)/$NAME"
else
  DIR="${DOTFILES_DIR:-$HOME/$NAME}"
  login="$(gh api user --jq .login)"
  if [ "$login" != "$OWNER" ]; then
    echo "gh のアクティブなアカウントが $login です。'gh auth switch -u $OWNER' で切り替えてください" >&2
    exit 1
  fi
  if gh repo view "$OWNER/$NAME" >/dev/null 2>&1; then
    echo "$OWNER/$NAME は、すでにあります。やり直すなら ./reset-dotfiles-demo.sh を使ってください" >&2
    exit 1
  fi
fi

if [ -e "$DIR" ]; then
  echo "$DIR が、すでにあります。消すか、DOTFILES_DIR で別の場所を指定してください" >&2
  exit 1
fi

mkdir -p "$DIR"
cp -r "$SAMPLE"/. "$DIR"/
cd "$DIR"

git init -q -b main
git config user.name "$OWNER"
git config user.email "${OWNER}@users.noreply.github.com"
git add .
echo "--- commit する内容 ---"
git status --short
git commit -q -m "feat: add personal .copilot for cloud sessions

Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>"

if [ "$DRY_RUN" = 1 ]; then
  echo "--- dry-run: $DIR にコミットまで作りました（リモートは作っていません）---"
  git log --oneline
  rm -rf "$(dirname "$DIR")"
  exit 0
fi

gh repo create "$OWNER/$NAME" --private --source . --push
echo "--- 作成しました: https://github.com/$OWNER/$NAME（private）。ローカル: $DIR ---"
