#!/usr/bin/env bash
# Issue 本文（標準入力）を渡して、緊急度と種類を判定する。
# 使い方: ./triage.sh < issue.txt
set -uo pipefail

THRESHOLD=0.8
ISSUE="$(cat)"

# 失敗したら「人のキュー」に落とす（Decision models は preview なので壊れる前提で書く）
fallback() { echo "→ 人のキューへ（理由: $1）"; exit 0; }

urgent_json=$(copilot -p "Does this issue need urgent escalation to the on-call engineer?" \
  --decision boolean --output-format json <<<"$ISSUE") || fallback "boolean の判定に失敗"

category_json=$(copilot -p "Which category fits this issue best?" \
  --decision choice --choice bug --choice feature --choice docs --choice needs-info \
  --output-format json <<<"$ISSUE") || fallback "choice の判定に失敗"

p_urgent=$(jq -r 'select(.type=="decision.result") | .answer.probability' <<<"$urgent_json")
category=$(jq -r 'select(.type=="decision.result") | .answer.value' <<<"$category_json")
tied=$(jq -r 'select(.type=="decision.result") | .answer.tied' <<<"$category_json")

echo "urgent=$p_urgent category=$category tied=$tied"

[ "$tied" = "true" ] && fallback "choice が同率（tied）"

if awk "BEGIN { exit !($p_urgent >= $THRESHOLD) }"; then
  echo "→ on-call に通知（category=$category）"
else
  echo "→ 通常キューにラベル付け（category=$category）"
fi
