---
name: diagram-lineart
description: 図解と線画の表現を作り、動画に取り込む。SVGの線が手書きのように描かれていく動き（hairline）、機械や製品の内部構造をななめ上から見たアイソメ図（anatomy）、その図が分解されて中身が見えていく展示動画（anatomy-reveal）を、作者が配布しているスキルに任せて作り、出力をMP4やRemotionの部品にする。「線が描かれていくアニメ」「ロゴを手書き風に登場させたい」「アイソメ図で仕組みを説明したい」「分解図」「製品の中身を見せる動画」「テアダウン」と言われたら使う。数式の図はvideo-assemblyのManim、立体を自由に動かす3Dはweb-3d-physicsを使う。
---

# diagram-lineart — 図解と線画

3つの道具はどれも作者が配布しているエージェントスキルです。作り方の本体はそれぞれの SKILL.md にあり、このスキルは「どれを使うか」「動画にどう取り込むか」を担当します。

| したいこと | 使うスキル | 出力 |
|---|---|---|
| 線画の図（漏斗、地形、カードの束など）がポインターに反応する。ロゴ・アイコンを線画で作り直す | hairline（`hairline-create`、`hairline-adopt`） | 単一のHTML（依存なし） |
| 仕組み・機械をアイソメ図で説明する（記事・ドキュメント・解説動画の1カット） | anatomy | HTML / SVG / React部品 |
| 実在の物（製品、道具、楽器、果物など）を分解して見せる展示動画 | anatomy-reveal | MP4（30fps、9:16・4:5・1:1・16:9、3〜60秒）と、分解できるHTML |
| 既にあるSVGのロゴ・図を、動画の中で線から描き起こすだけ | 道具は不要。Remotionで線を描く（下の手順4） | Remotionの部品 |

## 手順

### 1. スキルが入っているか確かめる
`~/.claude/skills/` かプロジェクトの `.claude/skills/` に `hairline-create`、`anatomy`、`anatomy-reveal` があるかを見ます。なければ、ユーザーの了承を得て video-pipeline の補助スクリプトで入れます。

```bash
bash <video-pipeline>/scripts/install_upstream_skills.sh --yes hairline anatomy anatomy-reveal
```

必要なもの: Node.js 20以上、Chrome / Chromium（見つからなければ `CHROME_PATH`）。anatomy-reveal はさらに ffmpeg と ImageMagick 7（`magick`）。

### 2. 配布元の SKILL.md の手順どおりに作る
選んだスキルの SKILL.md を全文読み、その手順に従います。このスキルの説明で上書きしません。共通する要点:

- どれも最初に案を2〜3出して選んでもらう手順がある。動画の流れの中で使うときは、動画の brief（伝えたいこと、比率、長さ）を案の条件として渡す
- hairline は `kernel.js` と `bench.html` を編集しない。図だけを書き、`look.mjs` で確かめる
- anatomy は実在の寸法・数字を集めてから部品を作り、`--audit` と画面の撮影で確かめる
- anatomy-reveal は `npm run check` → `npm run render` → `npm run encode` で `out/film.mp4` を作る。比率と長さは `node motion/build.mjs --duration 10 --ratio 16:9` で指定する
- 確かめる手順（ブラウザでの撮影、検査スクリプト）を省いたら、省いたと報告する

### 3. 動画に取り込む

| 出力 | 取り込み方 |
|---|---|
| anatomy-reveal の MP4 | そのまま素材にする。Remotionでは `public/` に置き `<Video src={staticFile("film.mp4")} />`（`@remotion/media`）。FFmpegで結合してもよい |
| hairline / anatomy の HTML（動く図） | [scripts/record_page.mjs](scripts/record_page.mjs) でブラウザの画面を録画し MP4 にする。hairline は `?play=1` を付けると自動で一周する |
| anatomy の SVG（静止図） | Remotionで `<Img src={staticFile("figure.svg")} />`。登場の動きは motion-animation の決まりで付ける |
| anatomy の React 部品 | Remotion に入れられるが、内部のアニメが時計で動く場合は書き出しで飛ぶ。動きが要るなら録画した MP4 を使う |

```bash
# hairline の図を 8 秒、1920x1080 で録画（Playwright か playwright-core が要る）
node scripts/record_page.mjs hairline-funnel.html --query play=1 --seconds 8 --size 1920x1080 --out out/funnel.mp4
```

録画は実時間で撮るため、フレーム単位で正確ではありません。カットの頭とお尻は、Remotion か FFmpeg で切りそろえます。

### 4. 既存のSVGを線から描き起こす（道具なし）
ロゴや図のSVGが既にあり、「線が描かれていく」だけでよいなら、Remotion の `@remotion/paths` で十分です。フレーム番号で描くので、書き出しても毎回同じ絵になります。

```tsx
import { evolvePath } from "@remotion/paths";
import { interpolate, useCurrentFrame, Easing } from "remotion";

export const DrawLogo: React.FC<{ d: string }> = ({ d }) => {
  const frame = useCurrentFrame();
  const progress = interpolate(frame, [0, 45], [0, 1], {
    extrapolateRight: "clamp", easing: Easing.bezier(0.65, 0, 0.35, 1),
  });
  const { strokeDasharray, strokeDashoffset } = evolvePath(progress, d);
  return (
    <svg viewBox="0 0 400 200">
      <path d={d} fill="none" stroke="currentColor" strokeWidth={2}
            strokeDasharray={strokeDasharray} strokeDashoffset={strokeDashoffset} />
    </svg>
  );
};
```

複数のパスは、開始フレームを2〜4フレームずつずらします。線を描き終えてから塗りをフェードインさせると、手書きから完成品への流れになります。

### 5. ライセンスと表記
3つとも MIT です（2026年11月時点）。anatomy-reveal は anatomy のキットを含むため、THIRD_PARTY_NOTICES.md を残します。作者はクレジット表記を求めています（ライセンスの条件ではない）。使った版（`.upstream` に記録したコミット）を credits.md に書きます。
