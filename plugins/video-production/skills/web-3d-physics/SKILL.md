---
name: web-3d-physics
description: 動画やWebページの3D演出と物理演出を作る。three.js（React Three Fiber）でシーンを組み、react-three-rapierで重力・衝突、react-postprocessingで光のにじみ・ぼかし・色調補正、three.quarksで炎・煙・火花の粒子、Tweakpaneでスライダー調整を行い、Blenderで本格的なモデリングとレンダリングをする。動画に書き出すときは物理と粒子をフレーム番号から決まる形にする。「3Dで見せたい」「物が落ちて転がる演出」「ブルームを効かせたい」「炎や火花のエフェクト」「パラメータをスライダーで調整したい」「Blenderでレンダリング」「3Dモデルを動画に入れたい」と言われたら使う。平面のアニメはmotion-animation、アイソメの図解はdiagram-lineartを使う。
---

# web-3d-physics — 3Dと物理演出

## 手順

### 1. Webの3Dか、Blenderか
| 条件 | 選ぶ |
|---|---|
| 形が単純（箱・球・文字・読み込んだモデル）で、データやテロップと一緒に動かす | three.js（React Three Fiber）。Remotion の `@remotion/three` でそのまま動画になる |
| 写実的な質感・複雑なモデリング・布や流体・長い本番レンダリング | Blender。連番PNGかMP4に書き出し、素材としてRemotion・FFmpegに渡す |
| Linux ARM64 の機械で作業する | 公式の Blender がない（video-pipeline の environments.md）。three.js で済む演出は three.js にする |

### 2. three.js のシーンを組む
基本の構成とコードは [references/r3f-stack.md](references/r3f-stack.md) にあります。

```bash
npm i three @react-three/fiber @react-three/drei @react-three/rapier @react-three/postprocessing three.quarks tweakpane
npm i -D @types/three
```

React Three Fiber・drei・rapier・postprocessing は版の組み合わせに制約があります（React 19 と R3F 9 など）。入れたら `npm ls three @react-three/fiber` で重複がないかを確かめます。

- 物理: `<Physics>` の中に `<RigidBody>` を置く。床は `type="fixed"`
- 仕上げ: `<EffectComposer>` に `<Bloom>`、`<DepthOfField>`、`<Vignette>`、`<ToneMapping>` などを足す。かけすぎると安っぽくなるので、Bloom は光る部分だけに効くよう `luminanceThreshold` を上げる
- 粒子: three.quarks の `BatchedRenderer` に `ParticleSystem` を登録し、毎フレーム `update(delta)` を呼ぶ
- 調整: Tweakpane で色・速さ・強さをスライダーにし、決まった値を `pane.exportState()` で JSON に残す。Remotion の Studio では、Tweakpane の代わりに zod のスキーマで同じことができる

### 3. 動画に書き出すときの決まり（重要）
Remotion は各フレームを並列・順不同で描きます。R3F の `useFrame`（実時間）で動かしたものは、書き出すと毎回違う絵になります。

| 動き | 書き出し用のやり方 |
|---|---|
| カメラ・物体の移動、回転 | `useCurrentFrame()` から `interpolate()` / `spring()` で計算する |
| 物理（落ちる、ぶつかる、転がる） | [scripts/bake_physics.mjs](scripts/bake_physics.mjs) で先に計算して JSON にし、フレーム番号で読む |
| 粒子（three.quarks） | フレームが戻ったら粒子系を作り直し、0 から今のフレームまで `update(1 / fps)` を繰り返す（下のコード）。短いカットに限る |
| Blender の出力 | 既に決まった連番画像・動画なので問題なし |

```bash
npm i -D @dimforge/rapier3d-compat
node <このスキル>/scripts/bake_physics.mjs scene.json --out public/baked.json
```

`scene.json` の書き方はスクリプト冒頭のコメントにあります。同じ入力からは毎回同じ JSON が出ます。

Remotion で読む:

```tsx
import { ThreeCanvas } from "@remotion/three";
import { staticFile, useCurrentFrame, useVideoConfig, delayRender, continueRender } from "remotion";
import { useEffect, useState } from "react";

type Baked = { fps: number; frames: number; bodies: Record<string, number[][]> };

export const PhysicsScene: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const [baked, setBaked] = useState<Baked | null>(null);
  const [handle] = useState(() => delayRender("baked physics"));
  useEffect(() => {
    fetch(staticFile("baked.json")).then((r) => r.json()).then((d) => { setBaked(d); continueRender(handle); });
  }, [handle]);
  if (!baked) return null;
  const pose = (id: string) => baked.bodies[id][Math.min(frame, baked.frames - 1)];
  const [x, y, z, qx, qy, qz, qw] = pose("cube1");
  return (
    <ThreeCanvas width={width} height={height} camera={{ position: [4, 3, 6], fov: 40 }}>
      <ambientLight intensity={0.4} />
      <directionalLight position={[5, 8, 5]} intensity={1.2} />
      <mesh position={[x, y, z]} quaternion={[qx, qy, qz, qw]}>
        <boxGeometry args={[0.5, 0.5, 0.5]} />
        <meshStandardMaterial color="#e8590c" />
      </mesh>
    </ThreeCanvas>
  );
};
```

### 4. Blender
自動化（Python スクリプト、コマンドラインでの書き出し）は [references/blender-headless.md](references/blender-headless.md)。長いレンダリングは CPU・GPU を長く占有するので、フレーム数と見込み時間を伝えてから始めます。まず 10 フレームほどを低いサンプル数で書き出して、1 フレームの時間を測ります。

### 5. 確かめる
- Remotion の Studio でコマ送りし、物理の着地・粒子の出始め・カメラの止まりを見る
- 書き出し後に `ffmpeg -ss <秒> -i out.mp4 -frames:v 1 check.png` で数か所を画像にして見る
- WebGL がソフトウェア描画になると遅い・効果が出ないことがある。Remotion では `--gl=angle`（Linux で GPU が使えないときは `--gl=swangle`）を試し、どれで書き出したかを報告する
