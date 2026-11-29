# Remotion と他の道具のつなぎ方

Remotion そのものの書き方は Remotion Skills（`remotion-best-practices` ほか）に従います。ここは、このプラグインの他のスキルの出力を Remotion に入れるときの決まりです。パッケージは `npx remotion add <パッケージ名>` で入れると、Remotion 本体と同じ版にそろいます。

## フォルダ

```text
video/
  public/           # staticFile() で読むもの: 音、画像、MP4、beats.json、captions.json、baked.json
  src/Root.tsx      # <Composition> の登録
  src/scenes/       # シーンごとの部品
  data/             # 量産用の props（001.json, 002.json ...）
```

## 量産（props）

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { z } from "zod";
import { Explainer } from "./scenes/Explainer";

export const explainerSchema = z.object({
  title: z.string(),
  points: z.array(z.string()).max(5),
  accent: z.string().default("#e8590c"),
});

export const Root: React.FC = () => (
  <Composition
    id="Explainer"
    component={Explainer}
    schema={explainerSchema}
    defaultProps={{ title: "タイトル", points: ["一つ目"], accent: "#e8590c" }}
    durationInFrames={30 * 20}
    fps={30}
    width={1920}
    height={1080}
  />
);
```

```bash
for f in data/*.json; do
  npx remotion render Explainer "out/$(basename "$f" .json).mp4" --props="$f"
done
```

長さがデータで変わるときは `calculateMetadata` で `durationInFrames` を決めます。

## ビートに合わせる（media-assets-audio の beats.json）

```tsx
import { Sequence, staticFile, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import beats from "../../public/beats.json"; // { fps, tempo, beats: [{ time, frame }], downbeats: [...] }

export const BeatCuts: React.FC<{ shots: React.ReactNode[] }> = ({ shots }) => {
  const { durationInFrames } = useVideoConfig();
  // 4拍ごとにカット。1〜2フレーム早めると音に乗って見える
  const cuts = beats.beats.filter((_, i) => i % 4 === 0).map((b) => Math.max(0, b.frame - 1));
  return (
    <>
      <Audio src={staticFile("bgm.mp3")} />
      {cuts.map((from, i) => (
        <Sequence key={i} from={from} durationInFrames={(cuts[i + 1] ?? durationInFrames) - from}>
          {shots[i % shots.length]}
        </Sequence>
      ))}
    </>
  );
};
```

`beats.json` の `fps` が Composition の fps と同じかを確かめます。違うときは `time` から `Math.round(time * fps)` で計算し直します。

## 字幕（media-assets-audio の captions.json）

```tsx
import { createTikTokStyleCaptions, type Caption } from "@remotion/captions";
import { useCurrentFrame, useVideoConfig } from "remotion";
import captions from "../../public/captions.json";

export const Subtitles: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const ms = (frame / fps) * 1000;
  const { pages } = createTikTokStyleCaptions({
    captions: captions as Caption[],
    combineTokensWithinMilliseconds: 1200,
  });
  const page = pages.find((p) => ms >= p.startMs && ms < p.startMs + p.durationMs);
  if (!page) return null;
  return (
    <div style={{ position: "absolute", bottom: 120, width: "100%", textAlign: "center",
                  fontSize: 64, fontFamily: "Noto Sans JP", color: "white",
                  textShadow: "0 0 12px rgba(0,0,0,.8)" }}>
      {page.tokens.map((t) => (
        <span key={t.fromMs} style={{ color: ms >= t.fromMs ? "#ffd43b" : "white" }}>{t.text}</span>
      ))}
    </div>
  );
};
```

Remotion Skills の `remotion-captions` は、Studio で編集できる Basic Captions 要素を使う方法を案内しています。手で直したい字幕はそちらを使います。

日本語は単語の区切りに空白がないため、`whisperx_to_captions.py` は語の前に空白を入れません。英語の字幕では、語の前に空白を入れる（`--space`）と `createTikTokStyleCaptions` の区切りが正しくなります。

## 他の道具の出力

| 出力 | 入れ方 |
|---|---|
| MP4（Manim、Blender、anatomy-reveal、録画した図） | `<Video src={staticFile("x.mp4")} />`（`@remotion/media`） |
| 透過の連番 PNG（Blender） | `<Img src={staticFile(\`render/frame_${String(frame + 1).padStart(4, "0")}.png\`)} />` |
| Lottie JSON | `@remotion/lottie` の `<Lottie>`（motion-animation の engines.md） |
| three.js のシーン | `@remotion/three` の `<ThreeCanvas>`（web-3d-physics） |
| ベイクした物理 | `baked.json` をフレーム番号で読む（web-3d-physics） |

## 書き出しの選択肢

```bash
npx remotion render <id> out/preview.mp4 --scale=0.5 --frames=0-89   # 一部を半分の大きさで
npx remotion render <id> out/video.mp4 --codec=h264 --crf=18
npx remotion render <id> out/alpha.mov --codec=prores --prores-profile=4444  # 透過
npx remotion render <id> out/video.mp4 --gl=angle        # WebGL を使うシーン
npx remotion still <id> out/thumb.png --frame=120          # サムネイル
```

オプションの正確な一覧は https://www.remotion.dev/docs/cli/render で確かめます。
