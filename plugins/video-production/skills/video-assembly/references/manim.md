# Manim（Community Edition）

3Blue1Brown の作者が自分用に作った版（ManimGL）と、コミュニティが保守する版（Manim Community Edition, `manim`）があります。ここでは文書と互換性が整っている Community Edition を使います。

## 入れる

Manim は cairo・pango（文字の描画）と ffmpeg を使います。数式（`MathTex`、`Tex`）には LaTeX も要ります。

| 機械 | システムの依存 |
|---|---|
| macOS | `brew install cairo pango pkg-config ffmpeg`。数式を使うなら `brew install --cask mactex-no-gui`（大きい）か BasicTeX |
| Ubuntu / Debian（x86_64・ARM64） | `apt install build-essential python3-dev libcairo2-dev libpango1.0-dev pkg-config ffmpeg`。数式を使うなら `texlive-latex-extra texlive-fonts-extra`（または `texlive-full`） |

Python 側は uv で、プロジェクトごとに入れます。

```bash
uv init explainer-math && cd explainer-math
uv add manim
uv run manim --version
```

ホストに何も入れたくないときは Docker を使います。公式イメージ `manimcommunity/manim` が使う機械の CPU（arm64 / amd64）に対応しているかを `docker manifest inspect manimcommunity/manim:stable` で確かめます。対応していなければ video-pipeline の environments.md の作業用コンテナで `uv add manim` します。

```bash
docker run --rm -v "$PWD":/manim manimcommunity/manim:stable manim -qm scene.py MyScene
```

## 書く

```python
# scene.py
from manim import *

class Pythagoras(Scene):
    def construct(self):
        title = Text("三平方の定理", font="Noto Sans CJK JP").scale(0.8).to_edge(UP)
        eq = MathTex("a^2", "+", "b^2", "=", "c^2").scale(1.5)
        self.play(Write(title))
        self.play(Write(eq), run_time=1.5)
        self.wait(0.5)
        self.play(Indicate(eq[4]))              # c^2 を強調
        tri = Polygon(ORIGIN, RIGHT * 3, UP * 4, color=YELLOW).shift(DOWN * 2 + LEFT * 1.5)
        self.play(eq.animate.to_edge(DOWN), Create(tri))
        self.wait(1)
```

- 変形の主役は `Transform`、`ReplacementTransform`、`TransformMatchingTex`（式の同じ部分を保ったまま組み替える）
- 長さは `run_time=`、緩急は `rate_func=`（`smooth`、`there_and_back`、`rush_into` など）
- フォント名は `fc-list :lang=ja family`（Linux）で確かめる。macOS は `"Hiragino Sans"` も使える
- `MathTex` の中に日本語は入れない。日本語は `Text` で別に置く

## 書き出し

| フラグ | 解像度とfps |
|---|---|
| `-ql` | 480p 15fps（確認用） |
| `-qm` | 720p 30fps |
| `-qh` | 1080p 60fps |
| `-qk` | 2160p 60fps |

```bash
uv run manim -qh --fps 30 scene.py Pythagoras          # Remotion と合わせて 30fps
uv run manim -qh -t scene.py Pythagoras                # 背景透過（.mov）
uv run manim -qh -r 1080,1920 scene.py Pythagoras      # 縦動画（幅,高さ の順）
```

出力は `media/videos/scene/<解像度>/Pythagoras.mp4`。Remotion や FFmpeg に渡す前に `ffprobe` で fps と解像度を確かめます。
