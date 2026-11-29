# Blender をコマンドラインで使う

## 入れる

| 機械 | 方法 | 実行ファイル |
|---|---|---|
| macOS | `brew install --cask blender` | `/Applications/Blender.app/Contents/MacOS/Blender` |
| Linux x86_64 | blender.org の公式版（tar.xz を展開） | 展開先の `blender` |
| Linux ARM64 | 公式版なし（2026年11月時点）。`apt install blender`（Ubuntu / Debian の版、古いことがある） | `/usr/bin/blender` |

`blender --version` で版を確かめ、報告に書きます。ARM64 のディストリビューション版は GPU（CUDA / OptiX）で描けないことが多いので、Cycles は CPU で動かす前提にします。

## 書き出し

```bash
# 1〜120 フレームを連番 PNG に（// は .blend のあるフォルダ）
blender -b scene.blend -E CYCLES -o //render/frame_#### -F PNG -s 1 -e 120 -a

# 1 枚だけ（確認用）
blender -b scene.blend -o //render/still_ -F PNG -f 60

# Python スクリプトを流して、引数を渡す（-- の後ろがスクリプトの引数）
blender -b scene.blend -P build_scene.py -- --text "Hello" --frames 90
```

- 画面のない機械では EEVEE が使えないことがある（OpenGL / EGL が要る）。そのときは Cycles を使う
- 試しの書き出しはサンプル数を下げる: スクリプト内で `bpy.context.scene.cycles.samples = 16`
- 連番 PNG は FFmpeg で動画にする（video-assembly の ffmpeg-recipes.md「連番画像から動画」）。透過が要るなら PNG の RGBA のまま Remotion に渡すか、ProRes 4444 にする

## Python で組む例

```python
# build_scene.py  —  blender -b -P build_scene.py -- --frames 90 --out //render/
import bpy, sys, math, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--frames", type=int, default=90)
ap.add_argument("--out", default="//render/frame_")
args = ap.parse_args(argv)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 64
scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
scene.render.fps = 30
scene.frame_start, scene.frame_end = 1, args.frames
scene.render.filepath = args.out
scene.render.image_settings.file_format = "PNG"

bpy.ops.mesh.primitive_cube_add(size=1)
cube = bpy.context.active_object
cube.rotation_euler = (0, 0, 0)
cube.keyframe_insert("rotation_euler", frame=1)
cube.rotation_euler = (0, 0, math.radians(360))
cube.keyframe_insert("rotation_euler", frame=args.frames)

bpy.ops.object.camera_add(location=(4, -4, 3), rotation=(math.radians(65), 0, math.radians(45)))
scene.camera = bpy.context.active_object
bpy.ops.object.light_add(type="SUN", location=(5, -5, 8))

bpy.ops.render.render(animation=True)
```

## three.js へ渡す
Blender で作ったモデルは glTF（`.glb`）で書き出し、three.js では drei の `useGLTF` で読みます。

```python
bpy.ops.export_scene.gltf(filepath="//model.glb", export_format="GLB", export_animations=True)
```
