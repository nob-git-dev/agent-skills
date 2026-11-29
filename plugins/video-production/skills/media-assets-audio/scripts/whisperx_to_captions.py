#!/usr/bin/env python3
"""単語タイムスタンプ付きの文字起こし JSON を、Remotion の Caption 配列と SRT にする（標準ライブラリのみ）。

読めるもの:
  - WhisperX の JSON（segments[].words[] に word/start/end/score、話者分離なら speaker）
  - faster-whisper 系の JSON（segments[].words[] に word/start/end/probability）
  - WhisperX の word_segments だけの JSON

    python3 whisperx_to_captions.py voice.json --out analysis/captions.json
    python3 whisperx_to_captions.py voice.json --out captions.json --srt captions.srt --max-chars 16
    python3 whisperx_to_captions.py voice_en.json --out captions.json --space   # 英語など空白区切りの言語

Caption の形（@remotion/captions）:
  {"text": str, "startMs": int, "endMs": int, "timestampMs": int|null, "confidence": float|null}
話者が分かるときは "speaker" も残す（Remotion は使わないが、話者ごとの色分けに使える）。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

CLOSING = set("、。，．,.!?！？」』）)]】…")


def load_words(data: dict) -> list[dict]:
    words: list[dict] = []
    segments = data.get("segments")
    if segments:
        for segment in segments:
            seg_words = segment.get("words") or []
            if not seg_words:  # 単語がない区間は区間ごと1語として扱う
                seg_words = [{"word": segment.get("text", ""), "start": segment.get("start"),
                              "end": segment.get("end"), "speaker": segment.get("speaker")}]
            for word in seg_words:
                item = dict(word)
                item.setdefault("speaker", segment.get("speaker"))
                item["_seg_start"], item["_seg_end"] = segment.get("start"), segment.get("end")
                words.append(item)
    elif data.get("word_segments"):
        words = [dict(w) for w in data["word_segments"]]
    else:
        raise ValueError("segments も word_segments もありません")
    return words


def fill_times(words: list[dict]) -> None:
    """数字や記号で start/end が欠けた語の時刻を、前後の語と区間の時刻から補う。"""
    for index, word in enumerate(words):
        if word.get("start") is None:
            prev_end = next((w.get("end") for w in reversed(words[:index]) if w.get("end") is not None), None)
            word["start"] = prev_end if prev_end is not None else word.get("_seg_start") or 0.0
        if word.get("end") is None:
            next_start = next((w.get("start") for w in words[index + 1:] if w.get("start") is not None), None)
            fallback = word.get("_seg_end")
            word["end"] = next_start if next_start is not None else (fallback if fallback is not None else word["start"])
        if word["end"] < word["start"]:
            word["end"] = word["start"]


def to_captions(words: list[dict], space: bool) -> list[dict]:
    captions = []
    for word in words:
        text = (word.get("word") or word.get("text") or "").strip()
        if not text:
            continue
        if space and captions and text[0] not in CLOSING:
            text = " " + text
        start_ms = int(round(float(word["start"]) * 1000))
        end_ms = max(start_ms, int(round(float(word["end"]) * 1000)))
        confidence = word.get("score", word.get("probability"))
        caption = {"text": text, "startMs": start_ms, "endMs": end_ms, "timestampMs": start_ms,
                   "confidence": None if confidence is None else round(float(confidence), 3)}
        if word.get("speaker"):
            caption["speaker"] = word["speaker"]
        captions.append(caption)
    return captions


def srt_time(ms: int) -> str:
    hours, rest = divmod(ms, 3_600_000)
    minutes, rest = divmod(rest, 60_000)
    seconds, millis = divmod(rest, 1000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{millis:03d}"


def to_srt(captions: list[dict], max_chars: int, max_gap_ms: int) -> str:
    """語を、文字数・句読点・無音・話者の変わり目で字幕の1枚にまとめる。"""
    blocks: list[list[dict]] = []
    for caption in captions:
        current = blocks[-1] if blocks else None
        if current:
            length = sum(len(c["text"]) for c in current)
            gap = caption["startMs"] - current[-1]["endMs"]
            ends_sentence = current[-1]["text"].strip()[-1:] in set("。．.!?！？")
            speaker_changed = caption.get("speaker") != current[-1].get("speaker")
            if length + len(caption["text"]) <= max_chars and gap <= max_gap_ms and not ends_sentence and not speaker_changed:
                current.append(caption)
                continue
        blocks.append([caption])
    lines = []
    for index, block in enumerate(blocks, 1):
        text = "".join(c["text"] for c in block).strip()
        lines += [str(index), f"{srt_time(block[0]['startMs'])} --> {srt_time(block[-1]['endMs'])}", text, ""]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, required=True, help="Caption 配列の JSON")
    parser.add_argument("--srt", type=Path, help="SRT も書く")
    parser.add_argument("--space", action="store_true", help="語の前に空白を入れる（英語など）")
    parser.add_argument("--max-chars", type=int, default=18, help="SRT の1枚あたりの最大文字数")
    parser.add_argument("--max-gap-ms", type=int, default=700, help="これより長い無音で SRT を区切る")
    args = parser.parse_args(argv)

    data = json.loads(args.input.read_text(encoding="utf-8"))
    words = load_words(data)
    fill_times(words)
    captions = to_captions(words, args.space)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(captions, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{args.out}: {len(captions)} captions", file=sys.stderr)
    if args.srt:
        args.srt.parent.mkdir(parents=True, exist_ok=True)
        args.srt.write_text(to_srt(captions, args.max_chars, args.max_gap_ms), encoding="utf-8")
        print(f"{args.srt}: SRT", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
