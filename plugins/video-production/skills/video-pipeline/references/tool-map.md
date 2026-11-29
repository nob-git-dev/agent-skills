# 20個の道具の一覧

ライセンスと導入方法は変わることがあります。ここに書いたのは2026年11月時点で配布元のページから確かめた内容です。使う前に配布元を確認し、食い違ったら配布元を正とします。「配布元で確認」と書いたものは、確認時点でページに明記がなかったか、条件が複雑なものです。

## 動きのデザインとアニメーション（motion-animation）

| 道具 | 何をするか | 配布元 | ライセンス | 導入 |
|---|---|---|---|---|
| motion-design-skill | 緩急・タイミング・振り付け・ディズニーの12原則をUI向けに教えるエージェントスキル。実装の道具を問わない | github.com/LottieFiles/motion-design-skill | MIT | `npx skills add LottieFiles/motion-design-skill` |
| Motion | Web・Reactの部品に、出現・スライド・ドラッグ追従・スクロール連動の動きを付ける（旧Framer Motion） | github.com/motiondivision/motion | MIT | `npm i motion` |
| GSAP | 細かい時間軸（タイムライン）の制御。ScrollTrigger、SplitText、DrawSVG、MorphSVGなどのプラグイン | github.com/greensock/GSAP | GSAP独自の無償ライセンス（配布元で確認） | `npm i gsap` |
| Lottie | After Effectsで作ったアニメをJSON（またはdotLottie）にしてWeb・アプリで再生する | github.com/airbnb/lottie-web | MIT | `npm i lottie-web`。Remotionでは `@remotion/lottie` |

## 図解と線画の表現（diagram-lineart）

| 道具 | 何をするか | 配布元 | ライセンス | 導入 |
|---|---|---|---|---|
| hairline | SVGの線画が描かれていく、ポインターに反応する図。スキル `hairline-create`（新規）と `hairline-adopt`（既存SVGを作り直す） | github.com/lucasmarkes/hairline | MIT | スキル: `npx skills add lucasmarkes/hairline`。ライブラリ: `npm i @lucasmarkes/hairline` |
| anatomy | 機械・仕組みを、ななめ上から見た詳細なアイソメ図（SVG、HTML、React）にする | github.com/wheresryan22/anatomy | MIT | `git clone https://github.com/wheresryan22/anatomy.git ~/.claude/skills/anatomy` または `npx skills add wheresryan22/anatomy -g -a claude-code` |
| anatomy-reveal | 物の図解が分解されて中身が見えていく展示動画（MP4, 30fps）を作る | github.com/annnguyentt/anatomy-reveal-skill | MIT（anatomyのキットを含む。THIRD_PARTY_NOTICES.mdを参照） | `git clone https://github.com/annnguyentt/anatomy-reveal-skill ~/.claude/skills/anatomy-reveal` |

## 3Dと物理演出（web-3d-physics）

| 道具 | 何をするか | 配布元 | ライセンス | 導入 |
|---|---|---|---|---|
| Blender | 無料の本格3D制作ソフト。モデリング、アニメ、レンダリング。Pythonで自動化できる | blender.org | GPL | Mac: `brew install --cask blender`。Linux x86_64: 公式版。Linux ARM64: 公式版なし（environments.md） |
| three.js | ブラウザで3Dを表示する。Webの3D演出の土台 | github.com/mrdoob/three.js | MIT | `npm i three`。Reactでは `@react-three/fiber` と `@react-three/drei` |
| react-three-rapier | 3Dの物体に重力・衝突の物理を付ける（Rapierエンジン） | github.com/pmndrs/react-three-rapier | MIT | `npm i @react-three/rapier` |
| react-postprocessing | 光のにじみ（Bloom）、被写界深度、色調補正などの仕上げ | github.com/pmndrs/react-postprocessing | MIT | `npm i @react-three/postprocessing` |
| three.quarks | 炎・煙・火花・魔法の粒子表現 | github.com/Alchemist0823/three.quarks | MIT | `npm i three.quarks` |
| Tweakpane | 色や速さをスライダーで動かして調整する操作パネル | github.com/cocopon/tweakpane | MIT | `npm i tweakpane` |

## 動画の組み立てと書き出し（video-assembly）

| 道具 | 何をするか | 配布元 | ライセンス | 導入 |
|---|---|---|---|---|
| Remotion | Reactのコードで動画を作り、MP4で書き出す。データを差し替えて量産できる | github.com/remotion-dev/remotion | Remotion License。個人と小規模な会社は無償、それ以外は会社向けライセンスが必要（条件は配布元で確認） | `npx create-video@latest` |
| Remotion Skills | AIにRemotionの正しい書き方を教えるスキル集。`remotion-best-practices` が総合入口 | github.com/remotion-dev/skills | 配布元で確認 | Remotionプロジェクト内: `npx remotion skills add`。それ以外: `npx skills add remotion-dev/skills` |
| Manim | 数式・図形がなめらかに変化していく解説アニメ（Community Edition） | github.com/ManimCommunity/manim | MIT | `uv add manim`（システムにcairo・pangoが必要。video-assembly参照） |
| FFmpeg | 動画・音声の変換、切り出し、結合、圧縮、字幕焼き込み | ffmpeg.org | LGPL / GPL（ビルドによる） | Mac: `brew install ffmpeg`。Ubuntu: `apt install ffmpeg` |

## 素材と音（media-assets-audio）

| 道具 | 何をするか | 配布元 | ライセンス | 導入 |
|---|---|---|---|---|
| Openverse | CCライセンスなどの画像・音を検索する無料サービス。匿名で使えるAPIがある | openverse.org / api.openverse.org | 作品ごとに異なる（結果のlicenseを必ず見る） | 不要。`scripts/openverse_search.py` |
| librosa | 音楽のテンポ・拍・音の立ち上がりを解析する | github.com/librosa/librosa | ISC | `uv run --with librosa`。`scripts/beats.py` |
| WhisperX | 音声を文字起こしし、単語ごとの時刻を付ける。話者分離もできる | github.com/m-bain/whisperX | 配布元で確認。話者分離のpyannoteモデルは、Hugging Faceで利用条件への同意が要る | `uvx whisperx`。references/whisperx.md |

## 参考: 20個をまとめた先行例
同じ20個を1つのパイプラインにまとめたリポジトリに github.com/depravatiob/claude-motion-studio があります。ライセンスの明記がなく、動作確認は作者の申告のみのため、このプラグインはそのコードを使わず、各道具の配布元だけを参照しています。
