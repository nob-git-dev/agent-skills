---
name: video-pipeline
description: 動画制作を、素材探し→動きの設計→図解・3D→字幕→書き出しの一つの流れとしてAIに任せるときの入口。Remotion・Manim・FFmpeg・GSAP・Motion・Lottie・three.js・Blender・hairline・anatomy・Openverse・librosa・WhisperXなど20個の道具から工程ごとに使うものを選び、実行環境（macOS / Linux ARM64のGPU機 / クラウドのx86コンテナ）を確かめて作業場を組む。「動画を作って」「解説動画を作りたい」「ロゴアニメを動画にして」「字幕付きで書き出して」「曲のビートに合わせて」「どの道具を使えばいい？」と言われたら最初に使う。個別工程だけの依頼は、各工程のスキル（motion-animation、diagram-lineart、web-3d-physics、video-assembly、media-assets-audio）を直接使ってよい。
---

# video-pipeline — 動画制作の入口

このプラグインは、動画を作る工程を5つの役割に分け、それぞれを1つのスキルにしています。このスキルは、どの工程を誰（どの道具）に任せるかを決め、作業場を組むところまでを担当します。

| 工程 | スキル | 主な道具 |
|---|---|---|
| 素材と音 | [media-assets-audio](../media-assets-audio/SKILL.md) | Openverse、librosa、WhisperX |
| 動きの設計 | [motion-animation](../motion-animation/SKILL.md) | motion-design-skill、Motion、GSAP、Lottie |
| 図解と線画 | [diagram-lineart](../diagram-lineart/SKILL.md) | hairline、anatomy、anatomy-reveal |
| 3Dと物理 | [web-3d-physics](../web-3d-physics/SKILL.md) | three.js、react-three-rapier、react-postprocessing、three.quarks、Tweakpane、Blender |
| 組み立てと書き出し | [video-assembly](../video-assembly/SKILL.md) | Remotion、Remotion Skills、Manim、FFmpeg |

20個の道具の一覧（公式URL、ライセンス、導入方法）は [references/tool-map.md](references/tool-map.md) にあります。

## 手順

### 1. 依頼を「完成品」に言い換える
次の5つを決めます。分からない項目は、ユーザーに聞く前に妥当な既定値を置き、置いたことを伝えます。

- 用途と比率: YouTube横（16:9, 1920x1080）、ショート縦（9:16, 1080x1920）、SNS正方形（1:1）
- 長さとフレームレート: 既定は30fps
- 中身の型: 解説（図・数式）、製品紹介（3D・分解図）、ロゴ・タイトル、データ（グラフ）、話している映像への字幕付け
- 音: ナレーション（字幕が要る）、BGM（ビート合わせが要る）、効果音
- 量産するか: データを差し替えて何本も作るならRemotionを土台にする

台本から作る場合は、文章は先に固めます（このリポジトリの `explainer-script` スキルが使えます）。

### 2. 土台を1つ選ぶ
最後に1本のMP4にまとめる「土台」を先に決めると、ほかの道具の出力形式が決まります。

| 中身 | 土台 | 理由 |
|---|---|---|
| テロップ・グラフ・図・3Dを組み合わせる、量産する | Remotion | Reactの部品として全部を1本のタイムラインに置ける |
| 数式・幾何の変形が主役 | Manim | 数式の変形アニメが標準機能。出力MP4をRemotionやFFmpegで後から結合してもよい |
| 撮影済み映像に字幕・BGMを足すだけ | FFmpeg | 再エンコードと字幕焼き込みだけで済む |
| 製品の分解展示が1本で完結 | anatomy-reveal | MP4まで自分で書き出す |

迷ったらRemotionにします。ほかの道具の出力（Manim・Blender・anatomy-revealのMP4、LottieのJSON、three.jsのシーン）をすべて取り込めます。

### 3. 実行環境を確かめる
道具の可否は機械ごとに違います。記憶で判断せず、最初に [scripts/check_env.sh](scripts/check_env.sh) を実行して、見つかった道具と足りない道具を確認します。

```bash
bash <このスキルのフォルダ>/scripts/check_env.sh
```

環境ごとの注意（Mac、ARM64 Linux GPU機、クラウドのx86コンテナ）は [references/environments.md](references/environments.md) を読みます。要点だけ挙げます。

- **ARM64 Linux（GB10などのGPU機）**: x86専用バイナリは動かない。Blenderの公式Linux版はx86_64向けのみで、ディストリビューションのパッケージ（版が古い）か、three.jsで代替する。WhisperXのGPU実行は、PyPIのaarch64向けCTranslate2がCPU版のため、そのままでは動かない。同じ機械にGPU版のfaster-whisperサービスがあれば、その単語タイムスタンプ付きJSONを使う
- **macOS（Apple Silicon）**: Homebrewで ffmpeg・blender・manimの依存を入れられる。WhisperXはCPU（int8）で動く
- **クラウドのコンテナ**: ネットワーク制限で外部API（Openverseなど）やモデルのダウンロードが止まることがある。止まったら、許可が必要なホスト名をユーザーに伝える
- Pythonの道具は `uv`（`uv run --with` や PEP 723 のインライン依存）か Docker で動かし、システムのPythonに `pip install` しない。プロジェクトの規約（CLAUDE.mdなど）があればそちらに従う

### 4. 他者が配布しているスキルを入れる（必要なものだけ）
次の6つは、作者が別に配布しているエージェントスキルです。このプラグインには本文を収録せず、導入と使い分けだけを案内します。各スキルのライセンスと最新の手順は配布元で確認します。

| 道具 | 使う場面 |
|---|---|
| LottieFiles/motion-design-skill | 動きの緩急・タイミングを決めるとき |
| remotion-dev/skills | Remotionのコードを書くとき |
| lucasmarkes/hairline | SVGの線画が描かれていく動き |
| wheresryan22/anatomy | 機械・製品のアイソメ図解 |
| annnguyentt/anatomy-reveal-skill | 図解が分解されていく展示動画 |

まとめて入れる補助スクリプト [scripts/install_upstream_skills.sh](scripts/install_upstream_skills.sh) は、既定では何を入れるかを表示するだけです。`--yes` を付けたときだけ取得します。ユーザーの許可なしに実行しません。

```bash
bash scripts/install_upstream_skills.sh --list                 # 一覧
bash scripts/install_upstream_skills.sh anatomy hairline       # 予定を表示
bash scripts/install_upstream_skills.sh --yes anatomy hairline # ~/.claude/skills へ取得
bash scripts/install_upstream_skills.sh --yes --project all    # ./.claude/skills へ取得
```

### 5. 作業場を作る
1本の動画につき1つのフォルダにします。

```text
<video-name>/
  brief.md          # 手順1で決めた完成品の条件
  assets/           # 画像・音・フォント（出典とライセンスを credits.md に）
  assets/credits.md
  analysis/         # beats.json, captions.json など解析結果
  scenes/           # Manim・Blender・anatomy-revealなど各道具の作業フォルダ
  video/            # Remotionプロジェクト（土台）
  out/              # 書き出し結果（コミットしない）
```

大きな素材・書き出し結果・モデルはGitにコミットしません。

### 6. 工程を順に進める
1. 素材と音: 音を先に確定する。BGMのビート（librosa）と、ナレーションの単語タイミング（WhisperX）が、映像のカット位置と字幕の時刻を決める
2. 動きの設計: シーンごとに「何を、どの順に、どのくらいの長さで」見せるかを決める。ここで尺が決まる
3. 図解・3D: 各シーンの部品を作る。最初は短いプレビューで確認する
4. 組み立て: 土台に全部を並べ、ビートと字幕の時刻に合わせる
5. 書き出し: まず低解像度・短い区間で通し、最後に本番の解像度で書き出す

### 7. 確認して報告する
- 書き出したMP4を `ffprobe` で確かめる（長さ、解像度、fps、音声トラックの有無）
- 数か所のフレームを画像に切り出して目で見る（`ffmpeg -ss 5 -i out/video.mp4 -frames:v 1 check.png`）
- 使った素材のライセンスと表記（credits.md）を一緒に渡す
- 報告では、確認できたこと（実際に書き出した、目で見た）と確認できていないこと（別の機械では未実行など）を分ける

## してはいけないこと
- ライセンスを確かめずに素材を使うこと。CCライセンスでも、表記が必要なもの（BY）、改変禁止（ND）、非営利のみ（NC）がある
- 実在の人物の声や顔を、本人の許可なく合成すること
- 長時間のレンダリングやモデルのダウンロードを、規模を伝えずに始めること。GPU・CPUを長く占有するときは事前に伝える
