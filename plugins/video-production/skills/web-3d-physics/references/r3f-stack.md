# React Three Fiber の構成例

API は版で変わります。書く前に、入れた版の README（pmndrs/react-three-fiber、pmndrs/react-three-rapier、pmndrs/react-postprocessing、Alchemist0823/three.quarks、cocopon/tweakpane）を確かめます。ここのコードは Webページでの対話的な確認用です。動画の書き出しでは SKILL.md の手順3に従い、実時間の `useFrame` を使わない形に直します。

## 物理 + 仕上げ（Webページで確認）

```tsx
import { Canvas } from "@react-three/fiber";
import { OrbitControls, Environment } from "@react-three/drei";
import { Physics, RigidBody, CuboidCollider } from "@react-three/rapier";
import { EffectComposer, Bloom, Vignette, ToneMapping } from "@react-three/postprocessing";

export function Scene() {
  return (
    <Canvas shadows camera={{ position: [4, 3, 6], fov: 40 }}>
      <color attach="background" args={["#0b0d12"]} />
      <directionalLight castShadow position={[5, 8, 5]} intensity={1.2} />
      <Environment preset="city" />
      <Physics gravity={[0, -9.81, 0]}>
        {Array.from({ length: 12 }, (_, i) => (
          <RigidBody key={i} position={[Math.sin(i) * 0.5, 2 + i * 0.6, Math.cos(i) * 0.5]} restitution={0.4}>
            <mesh castShadow>
              <boxGeometry args={[0.5, 0.5, 0.5]} />
              <meshStandardMaterial color="#e8590c" />
            </mesh>
          </RigidBody>
        ))}
        <RigidBody type="fixed">
          <CuboidCollider args={[5, 0.1, 5]} position={[0, -0.1, 0]} />
          <mesh receiveShadow rotation-x={-Math.PI / 2}>
            <planeGeometry args={[10, 10]} />
            <meshStandardMaterial color="#20232a" />
          </mesh>
        </RigidBody>
      </Physics>
      <EffectComposer>
        <Bloom luminanceThreshold={0.9} intensity={0.8} mipmapBlur />
        <Vignette offset={0.3} darkness={0.6} />
        <ToneMapping />
      </EffectComposer>
      <OrbitControls />
    </Canvas>
  );
}
```

- `CuboidCollider` の `args` は半分の長さ（half extents）。`bake_physics.mjs` の `size` は全長なので取り違えない
- 光らせたい物の色を `toneMapped={false}` と 1 を超える `emissive` にすると、Bloom がそこだけに効く

## three.quarks（粒子）

```ts
import * as THREE from "three";
import {
  BatchedRenderer, ParticleSystem, ConeEmitter, IntervalValue, ConstantValue,
  ConstantColor, RenderMode,
} from "three.quarks";

export function createSparks(scene: THREE.Scene) {
  const batch = new BatchedRenderer();
  const system = new ParticleSystem({
    duration: 2,
    looping: true,
    startLife: new IntervalValue(0.4, 0.9),
    startSpeed: new IntervalValue(2, 5),
    startSize: new IntervalValue(0.03, 0.08),
    startColor: new ConstantColor(new THREE.Vector4(1, 0.6, 0.2, 1)),
    worldSpace: true,
    maxParticle: 500,
    emissionOverTime: new ConstantValue(120),
    shape: new ConeEmitter({ radius: 0.1, angle: 0.4 }),
    material: new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, blending: THREE.AdditiveBlending }),
    renderMode: RenderMode.BillBoard,
  });
  batch.addSystem(system);
  scene.add(system.emitter);
  scene.add(batch);
  return { batch, system };
}
```

three.quarks のエディタ（quarks.art）で作ったエフェクトは JSON で書き出し、`QuarksLoader` で読み込めます。

### 動画用: フレームから粒子を決める

```ts
// frame が前より小さい（戻った・並列で飛んだ）ときは作り直して 0 から進める
let state: { batch: BatchedRenderer; frame: number } | null = null;
export function stepParticlesTo(frame: number, fps: number, make: () => BatchedRenderer) {
  if (!state || frame < state.frame) state = { batch: make(), frame: 0 };
  while (state.frame < frame) {
    state.batch.update(1 / fps);
    state.frame++;
  }
  return state.batch;
}
```

粒子の初期値に乱数が使われるため、完全に同じ絵にするには、作り直すたびに `Math.random` を種付きの乱数に差し替えます。長いカット（数百フレーム以上）では遅くなるので、粒子だけ別に連番画像へ書き出して重ねる方法も検討します。

## Tweakpane（調整パネル）

```ts
import { Pane } from "tweakpane";

const params = { color: "#e8590c", speed: 1.0, bloom: 0.8 };
const pane = new Pane({ title: "Look" });
pane.addBinding(params, "color");
pane.addBinding(params, "speed", { min: 0, max: 5, step: 0.1 });
pane.addBinding(params, "bloom", { min: 0, max: 3 });
pane.on("change", () => render());

// 決まった値を残す（動画の props や設定 JSON に貼る）
console.log(JSON.stringify(pane.exportState()));
```

Tweakpane は調整のための道具です。書き出す動画には決まった値を JSON で渡し、パネルは出しません。
