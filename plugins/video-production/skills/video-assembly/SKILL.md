---
name: video-assembly
description: 動画を組み立てて書き出す。RemotionでReactのコードから動画を作り（テロップ・グラフ・字幕・3Dを1本のタイムラインに並べ、データを差し替えて量産する）、Remotion Skillsで正しい書き方に従い、Manimで数式・図形が変化する解説アニメを作り、FFmpegで変換・切り出し・結合・圧縮・字幕の焼き込みをする。「MP4に書き出して」「Remotionで動画を作って」「データを差し替えて何本も作りたい」「数式のアニメ」「3Blue1Brownみたいに」「動画をつなげて」「圧縮して」「字幕を焼き込んで」「縦動画に変換」と言われたら使う。
---

# video-assembly — 組み立てと書き出し

## 手順

### 1. 土台を決める
video-pipeline の手順2で決めていればそれに従います。決めていなければ:

- テロップ・グラフ・図・3D・字幕を組み合わせる、量産する → **Remotion**
- 数式や幾何の変形が主役 → **Manim**（出力をRemotionかFFmpegで他と結合）
- 既にある映像の変換・切り出し・結合・字幕焼き込みだけ → **FFmpeg**

### 2. Remotion
最初に Remotion Skills（`remotion-dev/skills`）を入れ、コードを書くときは `remotion-best-practices` を読みます。Remotion は更新が速く、記憶にある API が古いことがあります。

```bash
npx create-video@latest --skills        # 新しく作る（スキルも入れる）
npx remotion skills add                 # 既存の Remotion プロジェクトにスキルを入れる
npx remotion studio                     # プレビュー
npx remotion compositions               # コンポジションIDの一覧
npx remotion render <id> out/video.mp4  # 書き出し（IDを必ず渡す）
```

このプラグインの他のスキルとつなぐときの決まりは [references/remotion.md](references/remotion.md) にあります。要点:

- 動きはすべて `useCurrentFrame()` から計算する（motion-animation の手順4）
- 量産は、変わる部分を `props`（zod のスキーマ付き）にして `--props=./data/001.json` で渡す
- 字幕は `@remotion/captions` の `Caption` 型の JSON で持つ。WhisperX などの出力は media-assets-audio の `whisperx_to_captions.py` で変換する
- ビート合わせは `beats.json` の `frames` を `<Sequence from>` に使う
- ライセンス: Remotion は、個人と小規模な会社は無償、それ以外の会社は会社向けライセンスが必要です。会社の仕事で使うときは `remotion-license` スキルか remotion.pro で条件を確かめるよう伝えます

Linux ARM64 では `npx remotion browser ensure` で Chrome Headless Shell を入れ、Remotion のドキュメントにある Linux の共有ライブラリを入れます。

### 3. Manim
[references/manim.md](references/manim.md) に、入れ方（uv、macOS、Linux、Docker）と日本語・数式の扱いがあります。

```bash
uv run manim -pql scene.py MyScene     # 低画質で確認（480p15）
uv run manim -qh scene.py MyScene      # 1080p60
uv run manim -qh --fps 30 scene.py MyScene   # Remotion と合わせて 30fps
```

- 出力は `media/videos/<scene>/<画質>/MyScene.mp4`
- 日本語は `Text("…", font="Noto Sans CJK JP")`。数式は `MathTex`（LaTeX が要る）
- Remotion に入れるときは fps と解像度を Remotion 側に合わせて書き出す

### 4. FFmpeg
よく使う形は [references/ffmpeg-recipes.md](references/ffmpeg-recipes.md) にあります（変換、切り出し、結合、縦横変換、音の差し替え、音量合わせ、字幕の焼き込み、連番画像から動画、確認用の画像の切り出し）。

- 元のファイルを上書きしない。出力は `out/` に別名で書く
- 切り出しを `-c copy` でするとキーフレームの位置でずれる。正確に切るときは再エンコードする

### 5. 書き出しの順番
1. 低解像度・短い区間で通す（Remotion: `--scale=0.5 --frames=0-89`、Manim: `-ql`）
2. 目で確かめる（Studio でのコマ送り、数か所の静止画）
3. 本番の解像度で書き出す。長くかかるときは見込み時間を伝えてから始める
4. `ffprobe` で確かめる

```bash
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate,channels -of compact out/video.mp4
```

### 6. 報告
書き出したファイルの場所、長さ・解像度・fps、使った素材と表記（credits.md）、確かめたことと確かめていないことを分けて伝えます。
