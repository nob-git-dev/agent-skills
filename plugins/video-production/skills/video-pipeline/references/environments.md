# 実行環境ごとの注意

まず `scripts/check_env.sh` で、その機械で実際に何が使えるかを確かめます。ここに書いたのは判断の手がかりで、機械の現状を上書きしません。プロジェクトの規約（CLAUDE.md、AGENTS.mdなど）がある場合はそちらが優先です。

## 共通

- Node.js 20以上（anatomy系は20.10以上。anatomyのCLIは22.20以上を求める版がある）
- FFmpeg（Remotion・Manim・anatomy-revealが内部で使う。Remotionは自前のFFmpegを同梱するが、確認や後処理には単体のffmpegがあると楽）
- Chrome / Chromium（hairline・anatomyの確認、anatomy-revealの描画、Remotionの描画）。見つからないときは `CHROME_PATH` で場所を渡す。Remotionは `npx remotion browser ensure` で専用のChrome Headless Shellを入れる
- Python の道具（librosa、WhisperX、Manim）は `uv` で動かす。システムのPythonへ `pip install` しない
- 日本語のテロップには日本語フォントが要る（Noto Sans CJK JP など）。Linuxでは `fonts-noto-cjk`

## macOS（Apple Silicon）

```bash
brew install ffmpeg node uv imagemagick
brew install --cask blender            # Blender（Apple Silicon版）
brew install pango pkg-config cairo    # Manim の依存
```

- Blenderの実行ファイル: `/Applications/Blender.app/Contents/MacOS/Blender`
- WhisperX は CPU で `--compute_type int8` を使う（Apple GPU には対応していない）
- Remotion の描画は Mac で問題なく動く

## Linux ARM64（NVIDIA GB10 などのGPU機）

x86_64 専用のバイナリは動きません。Docker イメージは `linux/arm64` に対応したものを選びます（`docker manifest inspect <image>` で確かめる）。

| 道具 | 状況（2026年11月時点の調査） | 対応 |
|---|---|---|
| Remotion | Linux arm64 は Chrome Headless Shell で対応 | `npx remotion browser ensure` と、Remotion のドキュメントにある Linux の共有ライブラリを入れる |
| Blender | 公式の Linux 版は x86_64 のみ。ARM64 は配布されていない | ディストリビューションのパッケージ（`apt install blender`、版が古い）を CPU（Cycles）で使う。最新機能が要るなら Mac で作る。Web で済む演出は three.js で代替する |
| WhisperX | PyPI の aarch64 向け CTranslate2 は CPU 版。GPU で動かすにはソースからのビルドが要る | CPU（int8）で動かすか、同じ機械に GPU 版の faster-whisper（CTranslate2 をソースビルドしたもの）のサービスがあれば、その単語タイムスタンプ付き JSON を使う。`scripts/whisperx_to_captions.py` は両方の JSON を読める |
| librosa | CPU のみで十分 | `uv run --with librosa` |
| Manim | Python パッケージ。cairo・pango が要る | `apt install libcairo2-dev libpango1.0-dev pkg-config ffmpeg` 後に `uv`。または下の Docker |
| three.js 系 | ブラウザで動く。描画は Chrome Headless Shell の WebGL（ソフトウェア描画になることがある） | Remotion で描画するときは `--gl=angle` などを試す（video-assembly 参照） |

### Docker でまとめる例（ARM64 / x86_64 の両方で同じ定義）

ホストを汚さずに Remotion・FFmpeg・Manim・librosa・WhisperX（CPU）を動かす作業用コンテナの例です。ベースイメージはどちらも `linux/arm64` に対応しています。ARM64 機での動作は、その機械で `docker compose build` して確かめてください。

```dockerfile
# Dockerfile
FROM node:22-bookworm-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /usr/local/bin/
RUN apt-get update && apt-get install -y --no-install-recommends \
      ffmpeg fonts-noto-cjk imagemagick git ca-certificates \
      libnss3 libdbus-1-3 libatk1.0-0 libatk-bridge2.0-0 libgbm1 libasound2 \
      libxrandr2 libxkbcommon0 libxfixes3 libxcomposite1 libxdamage1 \
      libpango-1.0-0 libcairo2 libcups2 \
      libcairo2-dev libpango1.0-dev pkg-config build-essential python3-dev \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /work
```

```yaml
# docker-compose.yml
services:
  video:
    build: .
    volumes:
      - ./:/work
      - uv-cache:/root/.cache/uv
    working_dir: /work
    command: sleep infinity
volumes:
  uv-cache:
```

```bash
docker compose up -d --build
docker compose exec video npx remotion render src/index.ts Main out/video.mp4
docker compose exec video uv run --with librosa python beats.py assets/bgm.mp3
```

## クラウドのコンテナ（x86_64）

- ここで作ったバイナリや Docker イメージは ARM64 機では動かないことがある。書き出し結果（MP4）は持ち出せるが、環境は持ち出さない
- ネットワークが許可制のことがある。Openverse の API（api.openverse.org）、Hugging Face（モデルのダウンロード）、GitHub（他者のスキルの取得）、Chrome のダウンロードが止まったら、必要なホスト名をユーザーに伝える
- コンテナは使い終わると消える。残したいものはコミットするか、外に書き出す（書き出し結果のMP4はコミットしない）
- 長いレンダリングには向かない。プレビュー（低解像度・短い区間）までをここで行い、本番の書き出しは手元の機械で行う選択肢をユーザーに示す
