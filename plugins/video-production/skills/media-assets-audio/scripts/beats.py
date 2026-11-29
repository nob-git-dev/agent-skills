# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["librosa>=0.10", "numpy"]
# ///
"""曲のテンポ・拍・音の立ち上がりを解析し、動画のフレーム番号つきの JSON にする。

    uv run beats.py bgm.mp3 --fps 30 --out analysis/beats.json
    uv run beats.py bgm.mp3 --fps 30 --beats-per-bar 3      # 3拍子

出力:
  {
    "source": "bgm.mp3", "fps": 30, "duration": 92.4, "tempo": 120.2,
    "beats":     [{"time": 0.51, "frame": 15}, ...],   # 拍
    "downbeats": [{"time": 0.51, "frame": 15}, ...],   # 小節の頭（拍を beats-per-bar ごとに数えた推定）
    "onsets":    [{"time": 0.02, "frame": 1, "strength": 0.83}, ...]  # 音の立ち上がり（強い順ではなく時刻順）
  }

小節の頭は、最初の拍を1拍目とみなした推定です。曲の頭に弱起（アウフタクト）があるとずれるので、
--offset-beats で何拍ずらすかを指定できます。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def analyze(path: Path, fps: int, beats_per_bar: int, offset_beats: int, onset_limit: int) -> dict:
    import librosa
    import numpy as np

    y, sr = librosa.load(str(path), sr=None, mono=True)
    duration = float(librosa.get_duration(y=y, sr=sr))
    tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr, units="frames")
    beat_times = librosa.frames_to_time(beat_frames, sr=sr)
    tempo_value = float(np.atleast_1d(tempo)[0])

    onset_env = librosa.onset.onset_strength(y=y, sr=sr)
    onset_frames = librosa.onset.onset_detect(onset_envelope=onset_env, sr=sr, units="frames")
    peak = float(onset_env.max()) or 1.0
    onsets = [(float(t), float(onset_env[f]) / peak)
              for f, t in zip(onset_frames, librosa.frames_to_time(onset_frames, sr=sr))]
    if onset_limit and len(onsets) > onset_limit:
        keep = sorted(sorted(onsets, key=lambda o: -o[1])[:onset_limit])
        onsets = keep

    def at(t: float) -> dict:
        return {"time": round(t, 4), "frame": int(round(t * fps))}

    beats = [at(float(t)) for t in beat_times]
    downbeats = [b for i, b in enumerate(beats) if (i - offset_beats) % beats_per_bar == 0 and i >= offset_beats]
    return {
        "source": path.name,
        "fps": fps,
        "duration": round(duration, 3),
        "duration_frames": int(round(duration * fps)),
        "tempo": round(tempo_value, 2),
        "beats_per_bar": beats_per_bar,
        "beats": beats,
        "downbeats": downbeats,
        "onsets": [{**at(t), "strength": round(s, 3)} for t, s in onsets],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("audio", type=Path)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--beats-per-bar", type=int, default=4)
    parser.add_argument("--offset-beats", type=int, default=0)
    parser.add_argument("--onset-limit", type=int, default=0, help="強い立ち上がりを最大何個残すか（0で全部）")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    if not args.audio.exists():
        print(f"ファイルがありません: {args.audio}", file=sys.stderr)
        return 2
    result = analyze(args.audio, args.fps, args.beats_per_bar, args.offset_beats, args.onset_limit)
    text = json.dumps(result, ensure_ascii=False, indent=1)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text + "\n", encoding="utf-8")
        print(f"{args.out}: tempo {result['tempo']} BPM, {len(result['beats'])} beats, "
              f"{len(result['onsets'])} onsets, {result['duration']}s", file=sys.stderr)
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
