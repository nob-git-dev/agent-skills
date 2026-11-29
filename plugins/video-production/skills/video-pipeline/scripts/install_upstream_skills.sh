#!/usr/bin/env bash
# 他者が配布している動画制作用のエージェントスキルを取得する。
# 既定は予定の表示だけ。--yes を付けたときだけ git clone する。既存のフォルダは上書きしない。
#
#   bash install_upstream_skills.sh --list
#   bash install_upstream_skills.sh anatomy hairline            # 予定を表示
#   bash install_upstream_skills.sh --yes anatomy hairline      # ~/.claude/skills へ
#   bash install_upstream_skills.sh --yes --project all         # ./.claude/skills へ
#   bash install_upstream_skills.sh --yes --dest DIR remotion   # 任意の場所へ（Codex など）
set -eu

# 名前|リポジトリ|リポジトリ内のスキルのパス（. はリポジトリ全体が1スキル）|説明
CATALOG='motion-design|https://github.com/LottieFiles/motion-design-skill.git|skills/motion-design|動きの緩急・タイミングの原則
hairline|https://github.com/lucasmarkes/hairline.git|skills/*|SVG線画が描かれる動き（hairline-create, hairline-adopt）
anatomy|https://github.com/wheresryan22/anatomy.git|.|アイソメ図解
anatomy-reveal|https://github.com/annnguyentt/anatomy-reveal-skill.git|.|分解して中身を見せる展示動画
remotion|https://github.com/remotion-dev/skills.git|skills/*|Remotion の書き方（remotion-best-practices ほか）'

yes=0
dest="$HOME/.claude/skills"
names=""
while [ $# -gt 0 ]; do
  case "$1" in
    --list) printf '%s\n' "$CATALOG" | awk -F'|' '{printf "%-15s %s\n  %s\n", $1, $4, $2}'; exit 0 ;;
    --yes) yes=1 ;;
    --project) dest="./.claude/skills" ;;
    --dest) shift; dest="$1" ;;
    -h|--help) sed -n 2,10p "$0"; exit 0 ;;
    all) names="$names $(printf '%s\n' "$CATALOG" | cut -d'|' -f1 | tr '\n' ' ')" ;;
    *) names="$names $1" ;;
  esac
  shift
done
[ -n "$names" ] || { echo "取得するスキル名を指定してください（--list で一覧、all で全部）" >&2; exit 2; }

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

for name in $names; do
  line="$(printf '%s\n' "$CATALOG" | awk -F'|' -v n="$name" '$1==n')"
  [ -n "$line" ] || { echo "不明な名前: $name（--list で確認）" >&2; exit 2; }
  repo="$(echo "$line" | cut -d'|' -f2)"
  sub="$(echo "$line" | cut -d'|' -f3)"
  if [ "$yes" -ne 1 ]; then
    echo "[予定] $name: $repo ($sub) -> $dest"
    continue
  fi
  mkdir -p "$dest"
  echo "[取得] $name: $repo"
  git clone --depth 1 --quiet "$repo" "$tmp/$name"
  commit="$(git -C "$tmp/$name" rev-parse --short HEAD)"
  if [ "$sub" = "." ]; then
    candidates="$tmp/$name"
  else
    candidates="$(ls -d "$tmp/$name"/$sub 2>/dev/null || true)"
  fi
  for src in $candidates; do
    [ -f "$src/SKILL.md" ] || continue
    if [ "$sub" = "." ]; then target="$dest/$name"; else target="$dest/$(basename "$src")"; fi
    if [ -e "$target" ]; then
      echo "  [skip] $target は既にある（更新するなら自分で削除してから再実行）"
      continue
    fi
    cp -R "$src" "$target"
    rm -rf "$target/.git"
    printf 'source: %s\ncommit: %s\n' "$repo" "$commit" > "$target/.upstream"
    echo "  [ok] $target ($commit)"
  done
done
[ "$yes" -eq 1 ] || echo "取得するには --yes を付けて再実行してください。"
