# Motion・GSAP・Lottie の使い方

API は版によって変わります。書く前に、プロジェクトの `package.json` の版と、公式ドキュメント（motion.dev、gsap.com/docs、airbnb.io/lottie）を確かめます。

## Motion（Webページ・React）

```bash
npm i motion
```

```tsx
import { motion, AnimatePresence, useReducedMotion } from "motion/react";

export function Card({ show }: { show: boolean }) {
  const reduce = useReducedMotion();
  return (
    <AnimatePresence>
      {show && (
        <motion.div
          initial={{ opacity: 0, y: reduce ? 0 : 24 }}
          animate={{ opacity: 1, y: 0, transition: { duration: 0.4, ease: [0.16, 1, 0.3, 1] } }}
          exit={{ opacity: 0, transition: { duration: 0.25, ease: [0.7, 0, 0.84, 0] } }}
        />
      )}
    </AnimatePresence>
  );
}
```

- ドラッグ追従: `<motion.div drag dragConstraints={ref} />`
- スクロール連動: `useScroll()` と `useTransform()`
- 子要素のずらし: 親の `variants` に `transition: { staggerChildren: 0.08 }`
- React以外: `import { animate, scroll, inView } from "motion"`
- **動画の書き出しには使わない**（時計で動くため）。Remotionでは `interpolate()` / `spring()` に置き換える

## GSAP

```bash
npm i gsap @gsap/react
```

```ts
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { SplitText } from "gsap/SplitText";
gsap.registerPlugin(ScrollTrigger, SplitText);

const tl = gsap.timeline({ defaults: { ease: "power3.out", duration: 0.5 } });
tl.from(".title", { y: 40, opacity: 0 })
  .from(".sub", { y: 20, opacity: 0 }, "-=0.3")       // 前の動きと重ねる
  .from(".item", { opacity: 0, x: -20, stagger: 0.08 });
```

- Reactでは `useGSAP(() => { ... }, { scope: ref })`（`@gsap/react`）で後片付けまで任せる
- スクロール演出: `scrollTrigger: { trigger: ".sec", start: "top 70%", scrub: true }`
- SVGの線描き: DrawSVG（`drawSVG: "0% 100%"`）。プラグインの利用条件は gsap.com で確認する

### Remotion で GSAP を使う（フレーム同期）

```tsx
import { useCurrentFrame, useVideoConfig } from "remotion";
import { useLayoutEffect, useRef } from "react";
import gsap from "gsap";

export const GsapScene: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const root = useRef<HTMLDivElement>(null);
  const tl = useRef<gsap.core.Timeline>();

  useLayoutEffect(() => {
    const ctx = gsap.context(() => {
      tl.current = gsap.timeline({ paused: true })
        .from(".title", { y: 40, opacity: 0, duration: 0.5, ease: "power3.out" })
        .from(".item", { opacity: 0, x: -20, stagger: 0.08 });
    }, root);
    return () => ctx.revert();
  }, []);

  useLayoutEffect(() => {
    tl.current?.seek(frame / fps, false); // 毎フレーム、時刻を合わせる
  }, [frame, fps]);

  return <div ref={root}>{/* .title, .item */}</div>;
};
```

## Lottie

```bash
npm i lottie-web                  # Webページ
npm i @lottiefiles/dotlottie-web  # .lottie（dotLottie）形式
npx remotion add @remotion/lottie # Remotion（Remotion本体と同じ版にそろう）
```

Webページ:

```ts
import lottie from "lottie-web";
const anim = lottie.loadAnimation({
  container: el, renderer: "svg", loop: false, autoplay: true, path: "/anim/logo.json",
});
```

Remotion（フレームに同期）:

```tsx
import { Lottie, LottieAnimationData } from "@remotion/lottie";
import { useEffect, useState } from "react";
import { cancelRender, continueRender, delayRender, staticFile } from "remotion";

export const Logo: React.FC = () => {
  const [handle] = useState(() => delayRender("lottie"));
  const [data, setData] = useState<LottieAnimationData | null>(null);
  useEffect(() => {
    fetch(staticFile("logo.json")).then((r) => r.json())
      .then((json) => { setData(json); continueRender(handle); })
      .catch((e) => cancelRender(e));
  }, [handle]);
  return data ? <Lottie animationData={data} /> : null;
};
```

- After Effects からの書き出しは Bodymovin プラグイン（または LottieFiles のプラグイン）で JSON にする
- 対応していない AE の機能（一部のエフェクト、表現式）は再生されない。書き出したら必ずブラウザで再生して確かめる
- 素材の Lottie を使うときは、配布元の利用条件を credits.md に書く
