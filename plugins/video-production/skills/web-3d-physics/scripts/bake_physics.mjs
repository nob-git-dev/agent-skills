#!/usr/bin/env node
// 物理演算を固定の時間刻みで先に計算し、フレームごとの位置と回転を JSON に書き出す（ベイク）。
// 動画の書き出しはフレームが並列・順不同で描かれるため、実時間で物理を動かすと毎回結果が変わる。
// ベイクした JSON を Remotion でフレーム番号から読むと、毎回同じ絵になる。
//
//   node bake_physics.mjs scene.json --out baked.json
//
// 必要: 作業フォルダに @dimforge/rapier3d-compat（npm i -D @dimforge/rapier3d-compat）
//
// scene.json の例:
// {
//   "fps": 30, "frames": 120, "substeps": 4, "gravity": [0, -9.81, 0],
//   "bodies": [
//     { "id": "floor", "type": "fixed", "shape": "box", "size": [10, 0.2, 10], "position": [0, -0.1, 0] },
//     { "id": "cube1", "type": "dynamic", "shape": "box", "size": [0.5, 0.5, 0.5],
//       "position": [0, 3, 0], "rotation": [0.3, 0.2, 0], "restitution": 0.4, "friction": 0.6,
//       "linvel": [0, 0, 0], "angvel": [0, 0, 0], "density": 1 },
//     { "id": "ball", "type": "dynamic", "shape": "ball", "radius": 0.3, "position": [0.4, 5, 0] }
//   ]
// }
// size は箱の辺の長さ（three.js の BoxGeometry と同じ）。rotation はオイラー角（ラジアン, XYZ順）。
//
// 出力: { fps, frames, bodies: { id: [[x,y,z,qx,qy,qz,qw], ...] } }  フレーム0が初期状態。
import { readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { join } from "node:path";

const args = process.argv.slice(2);
const input = args.find((a) => !a.startsWith("--"));
const outIndex = args.indexOf("--out");
const out = outIndex >= 0 ? args[outIndex + 1] : "baked.json";
if (!input) {
  console.error("usage: node bake_physics.mjs scene.json [--out baked.json]");
  process.exit(2);
}

let RAPIER;
try {
  RAPIER = createRequire(join(process.cwd(), "noop.js"))("@dimforge/rapier3d-compat");
} catch {
  console.error("@dimforge/rapier3d-compat が見つかりません。作業フォルダで npm i -D @dimforge/rapier3d-compat を実行してください。");
  process.exit(1);
}
await RAPIER.init();

const scene = JSON.parse(readFileSync(input, "utf8"));
const fps = scene.fps ?? 30;
const frames = scene.frames ?? fps * 4;
const substeps = Math.max(1, scene.substeps ?? 4);
const [gx, gy, gz] = scene.gravity ?? [0, -9.81, 0];

function eulerToQuat([x, y, z] = [0, 0, 0]) {
  // three.js の既定（XYZ順）と同じ変換
  const c1 = Math.cos(x / 2), c2 = Math.cos(y / 2), c3 = Math.cos(z / 2);
  const s1 = Math.sin(x / 2), s2 = Math.sin(y / 2), s3 = Math.sin(z / 2);
  return {
    x: s1 * c2 * c3 + c1 * s2 * s3,
    y: c1 * s2 * c3 - s1 * c2 * s3,
    z: c1 * c2 * s3 + s1 * s2 * c3,
    w: c1 * c2 * c3 - s1 * s2 * s3,
  };
}

const world = new RAPIER.World({ x: gx, y: gy, z: gz });
world.timestep = 1 / fps / substeps;

const bodies = [];
for (const b of scene.bodies ?? []) {
  if (!b.id) throw new Error("各 body に id が必要です");
  const desc = (b.type === "fixed" ? RAPIER.RigidBodyDesc.fixed()
    : b.type === "kinematic" ? RAPIER.RigidBodyDesc.kinematicPositionBased()
    : RAPIER.RigidBodyDesc.dynamic());
  const [px, py, pz] = b.position ?? [0, 0, 0];
  desc.setTranslation(px, py, pz).setRotation(eulerToQuat(b.rotation));
  if (b.linvel) desc.setLinvel(...b.linvel);
  if (b.angvel) desc.setAngvel({ x: b.angvel[0], y: b.angvel[1], z: b.angvel[2] });
  const body = world.createRigidBody(desc);
  let collider;
  if (b.shape === "ball") collider = RAPIER.ColliderDesc.ball(b.radius ?? 0.5);
  else if (b.shape === "box" || !b.shape) {
    const [sx, sy, sz] = b.size ?? [1, 1, 1];
    collider = RAPIER.ColliderDesc.cuboid(sx / 2, sy / 2, sz / 2);
  } else if (b.shape === "capsule") collider = RAPIER.ColliderDesc.capsule((b.height ?? 1) / 2, b.radius ?? 0.25);
  else throw new Error(`未対応の shape: ${b.shape}（box, ball, capsule）`);
  collider.setRestitution(b.restitution ?? 0.2).setFriction(b.friction ?? 0.6).setDensity(b.density ?? 1);
  world.createCollider(collider, body);
  bodies.push({ id: b.id, body, track: [] });
}

const round = (v) => Math.round(v * 1e5) / 1e5;
function record() {
  for (const item of bodies) {
    const t = item.body.translation();
    const r = item.body.rotation();
    item.track.push([t.x, t.y, t.z, r.x, r.y, r.z, r.w].map(round));
  }
}

record();
for (let f = 1; f < frames; f++) {
  for (let s = 0; s < substeps; s++) world.step();
  record();
}

const result = { fps, frames, bodies: Object.fromEntries(bodies.map((b) => [b.id, b.track])) };
writeFileSync(out, JSON.stringify(result));
console.log(`${out}: ${bodies.length} bodies x ${frames} frames @ ${fps}fps`);
