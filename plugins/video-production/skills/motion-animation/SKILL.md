---
name: motion-animation
description: 動画やWebページの動きを設計して実装する。緩急（イージング）・長さ・順番（振り付け）を先に決め、Motion・GSAP・Lottieから道具を選び、動画に書き出すときはフレーム番号で動きを決めて毎回同じ絵になるようにする。「気持ちいい動きにして」「アニメが機械的」「ふわっと出したい」「スクロールに合わせて動かしたい」「ロゴアニメ」「テロップの出し方」「After Effectsのアニメを使いたい」「GSAPやLottieをRemotionで使いたい」と言われたら使う。3Dの動きはweb-3d-physics、SVG線画の描画はdiagram-lineartを使う。
---

# motion-animation — 動きの設計とアニメーション

AIが素で書く動きは、全部が同じ長さ・同じ `ease-in-out`・同時に動く、になりがちです。このスキルは、実装の前に「何を、どの順に、どの速さで」を決めさせ、道具に落とします。

## 手順

### 1. 動きの目的を1つに決める
要素ごとに、動きが何のためにあるかを1語で決めます。目的のない動きは足さない。

- 注意を向ける（見出し、強調したい数字）
- 関係を示す（Aから矢印が伸びてBへ）
- 状態の変化を示す（前→後、増えた・減った）
- 雰囲気を出す（背景、ブランドらしさ）

LottieFilesの `motion-design` スキルが入っていれば、その8段階のチェックリスト（感情の狙い、性格、主な属性、長さ、イージングなど）を使います。入っていなければ [references/motion-principles.md](references/motion-principles.md) の要点で足ります。導入は video-pipeline の `install_upstream_skills.sh motion-design`。

### 2. 長さ・緩急・順番を決める
[references/motion-principles.md](references/motion-principles.md) の表から決め、シーンの表（要素、目的、開始フレーム、長さ、イージング）にしてから実装します。動画では次も決めます。

- 文字を読ませる時間: 日本語は1秒あたりおよそ6〜8文字。出てから消えるまでを「文字数÷7秒＋0.5秒」以上にする
- 出る→留まる→消える の3つを分け、留まる時間を一番長くする
- 同時に動くものは主役1つ。ほかは少し遅らせる（ずらし、stagger）

### 3. 道具を選ぶ

| 状況 | 道具 |
|---|---|
| Reactの部品に出現・退場・ドラッグ・レイアウト変化を付ける（Webページ） | Motion（`motion/react`） |
| 複数要素を秒単位で細かく並べる、スクロール連動、文字分割、SVGの線描き・変形 | GSAP（ScrollTrigger、SplitText、DrawSVG、MorphSVG） |
| デザイナーがAfter Effectsで作ったアニメをそのまま使う、アイコン・ローディング | Lottie（JSON / dotLottie） |
| Remotionで書き出す動画のテロップ・図形 | Remotionの `interpolate()` と `spring()`。GSAPやLottieは下の方法で同期させる |

### 4. 動画に書き出すときの決まり（重要）
Remotionなどで書き出すとき、絵はフレームごとに別々に（並列に、順不同で）描かれます。時計（実時間）で動くアニメは、書き出すと飛んだり止まったりします。

- 動きは必ず「今のフレーム番号」から計算する（Remotionの `useCurrentFrame()`）
- CSSの `transition`・`animation`、Motionの `animate()`、GSAPの自動再生、`requestAnimationFrame` は書き出しに使わない
- GSAPは一時停止したタイムラインを作り、毎フレーム `tl.seek(frame / fps)` で位置を合わせる
- Lottieは `@remotion/lottie` の `<Lottie>` を使う（フレームに同期する）
- 乱数は `random("seed")`（Remotion）のように種を固定する

コード例は [references/engines.md](references/engines.md)。

### 5. 確かめる
- Webページ: 実際に動かし、`prefers-reduced-motion` のときに動きを減らす（Motionは `useReducedMotion`、GSAPは `gsap.matchMedia()`）
- 動画: スタジオ（`npx remotion studio`）でコマ送りし、出る瞬間・留まり・消える瞬間の3点を見る。書き出し後に数フレームを画像に切り出して確かめる
- 報告には、決めた長さ・イージングの表を添える
