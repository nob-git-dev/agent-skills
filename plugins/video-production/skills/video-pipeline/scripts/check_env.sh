#!/usr/bin/env bash
# 動画制作の道具が、この機械で使えるかを確かめる。何もインストールしない。
# macOS の bash 3.2 と Linux の bash の両方で動く。
set -u

os="$(uname -s)"
arch="$(uname -m)"
echo "== 機械"
echo "OS: $os / CPU: $arch"
case "$os-$arch" in
  Darwin-arm64) profile="mac-apple-silicon" ;;
  Darwin-*) profile="mac-intel" ;;
  Linux-aarch64|Linux-arm64) profile="linux-arm64" ;;
  Linux-x86_64) profile="linux-x86_64" ;;
  *) profile="other" ;;
esac
echo "プロファイル: $profile"
if [ -f /.dockerenv ] || grep -qa 'docker\|containerd' /proc/1/cgroup 2>/dev/null; then
  echo "コンテナ内で実行中"
fi

missing=""
have() { command -v "$1" >/dev/null 2>&1; }
show() { # name, command, version-args
  if have "$2"; then
    v="$("$2" $3 2>&1 | head -n 1)"
    printf "  [ok] %-12s %s\n" "$1" "$v"
  else
    printf "  [--] %-12s 見つからない\n" "$1"
    missing="$missing $1"
  fi
}

echo "== 基本"
show node node --version
show npx npx --version
show ffmpeg ffmpeg -version
show ffprobe ffprobe -version
show uv uv --version
show docker docker --version
show git git --version
show magick magick -version

echo "== ブラウザ（hairline / anatomy / Remotion の確認・描画）"
chrome=""
if [ -n "${CHROME_PATH:-}" ] && [ -x "${CHROME_PATH}" ]; then chrome="$CHROME_PATH"; fi
for c in google-chrome google-chrome-stable chromium chromium-browser; do
  [ -z "$chrome" ] && have "$c" && chrome="$(command -v "$c")"
done
for c in "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
         "/Applications/Chromium.app/Contents/MacOS/Chromium" \
         /opt/pw-browsers/chromium*/chrome-linux/chrome; do
  [ -z "$chrome" ] && [ -x "$c" ] && chrome="$c"
done
if [ -n "$chrome" ]; then
  echo "  [ok] chrome       $chrome"
else
  echo "  [--] chrome       見つからない（CHROME_PATH で指定できる。Remotion は npx remotion browser ensure）"
  missing="$missing chrome"
fi

echo "== 3D"
blender=""
have blender && blender="$(command -v blender)"
[ -z "$blender" ] && [ -x /Applications/Blender.app/Contents/MacOS/Blender ] && blender=/Applications/Blender.app/Contents/MacOS/Blender
if [ -n "$blender" ]; then
  echo "  [ok] blender      $("$blender" --version 2>/dev/null | head -n 1)"
else
  echo "  [--] blender      見つからない"
  missing="$missing blender"
fi

echo "== GPU"
if have nvidia-smi; then
  nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader 2>/dev/null | sed 's/^/  [ok] nvidia       /'
else
  echo "  [--] nvidia       nvidia-smi なし（WhisperX は CPU で動かす）"
fi

echo "== 日本語フォント"
if have fc-list; then
  if fc-list :lang=ja 2>/dev/null | grep -q .; then
    echo "  [ok] fonts-ja     $(fc-list :lang=ja family 2>/dev/null | head -n 1)"
  else
    echo "  [--] fonts-ja     日本語フォントなし（Linux: fonts-noto-cjk）"
  fi
elif [ "$os" = "Darwin" ]; then
  echo "  [ok] fonts-ja     macOS 標準（ヒラギノ）"
fi

echo "== Agent Skills（他者配布分）"
for d in "$HOME/.claude/skills" "./.claude/skills" "./.agents/skills"; do
  [ -d "$d" ] || continue
  for s in motion-design hairline-create anatomy anatomy-reveal remotion-best-practices; do
    [ -e "$d/$s" ] && echo "  [ok] $s ($d)"
  done
done

echo "== この機械での注意"
case "$profile" in
  linux-arm64)
    echo "  - x86_64 専用バイナリは動かない。Docker イメージは linux/arm64 対応を選ぶ"
    echo "  - Blender の公式 Linux 版は x86_64 のみ。apt 版か three.js で代替"
    echo "  - WhisperX の GPU 実行は CTranslate2 のソースビルドが要る。既存の GPU faster-whisper サービスがあればその JSON を使う"
    ;;
  mac-apple-silicon)
    echo "  - 不足分は Homebrew で入る: brew install ffmpeg node uv imagemagick; brew install --cask blender"
    echo "  - WhisperX は CPU (--compute_type int8)"
    ;;
  linux-x86_64)
    echo "  - クラウドのコンテナなら、外部ホストへの接続が許可制のことがある"
    ;;
esac
if [ -n "$missing" ]; then
  echo "== 見つからない道具:$missing"
fi
exit 0
