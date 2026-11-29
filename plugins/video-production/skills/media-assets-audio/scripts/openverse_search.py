#!/usr/bin/env python3
"""Openverse で、自由に使える画像・音を検索する（標準ライブラリのみ）。

    python3 openverse_search.py audio "whoosh" --license-type commercial --length short
    python3 openverse_search.py images "mountain sunrise" --license cc0,by --page-size 10
    python3 openverse_search.py audio "piano loop" --download assets/sfx --credits assets/credits.md

結果は JSON（--format json）か表で出す。--download を付けたときだけファイルを取得し、
そのときは --credits の Markdown に出典・作者・ライセンスを追記する。
API: https://api.openverse.org/v1/  匿名で使えるが回数制限がある（429 が返ったら待つ）。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.openverse.org/v1"
USER_AGENT = "video-production-skill/0.1 (+https://github.com/nob-git-dev/agent-skills)"
FIELDS = ("id", "title", "creator", "creator_url", "license", "license_version", "license_url",
          "url", "foreign_landing_url", "provider", "source", "filetype", "duration",
          "width", "height", "attribution")


def build_url(kind: str, query: str, args: argparse.Namespace) -> str:
    params = {"q": query, "page_size": str(args.page_size), "page": str(args.page)}
    for key in ("license", "license_type", "category", "extension", "length", "aspect_ratio", "size", "source"):
        value = getattr(args, key, None)
        if value:
            params[key] = value
    if args.mature:
        params["mature"] = "true"
    return f"{API}/{kind}/?{urllib.parse.urlencode(params)}"


def fetch_json(url: str, retries: int = 3) -> dict:
    for attempt in range(retries):
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            if error.code == 429 and attempt < retries - 1:
                wait = int(error.headers.get("Retry-After") or 2 ** (attempt + 1))
                print(f"429 Too Many Requests: {wait}秒待ちます", file=sys.stderr)
                time.sleep(wait)
                continue
            raise
    raise RuntimeError("unreachable")


def simplify(item: dict) -> dict:
    result = {key: item.get(key) for key in FIELDS if item.get(key) not in (None, "")}
    if "duration" in result:  # Openverse の音の長さはミリ秒
        result["duration_sec"] = round(result.pop("duration") / 1000, 2)
    return result


def license_label(item: dict) -> str:
    code = (item.get("license") or "").lower()
    version = item.get("license_version") or ""
    if code in ("cc0", "pdm"):
        return code.upper()
    return f"CC {code.upper()} {version}".strip()


def license_notes(item: dict) -> list[str]:
    code = (item.get("license") or "").lower()
    notes = []
    if code not in ("cc0", "pdm"):
        notes.append("表記が必要")
    if "nc" in code.split("-"):
        notes.append("非営利のみ")
    if "nd" in code.split("-"):
        notes.append("改変禁止（切り出し・加工・BGM化に注意）")
    if "sa" in code.split("-"):
        notes.append("同じライセンスで公開")
    return notes


def credit_line(item: dict) -> str:
    if item.get("attribution"):
        text = item["attribution"].replace("\n", " ").strip()
    else:
        text = f"\"{item.get('title') or item.get('id')}\" by {item.get('creator') or 'unknown'} ({license_label(item)})"
    landing = item.get("foreign_landing_url") or item.get("url") or ""
    notes = "、".join(license_notes(item))
    return f"- {text} — {landing}" + (f"（{notes}）" if notes else "")


def safe_name(item: dict) -> str:
    stem = re.sub(r"[^\w\-]+", "_", (item.get("title") or "untitled"))[:60].strip("_") or "untitled"
    ext = item.get("filetype") or Path(urllib.parse.urlparse(item.get("url", "")).path).suffix.lstrip(".") or "bin"
    return f"{stem}_{str(item.get('id', ''))[:8]}.{ext}"


def download(item: dict, directory: Path) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / safe_name(item)
    if target.exists():
        return target
    request = urllib.request.Request(item["url"], headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=60) as response, open(target, "wb") as handle:
        handle.write(response.read())
    return target


def print_table(kind: str, items: list[dict]) -> None:
    for index, item in enumerate(items, 1):
        size = (f"{item.get('duration_sec')}s" if kind == "audio"
                else f"{item.get('width')}x{item.get('height')}")
        notes = "、".join(license_notes(item)) or "表記不要"
        print(f"{index:2d}. {item.get('title', '')[:50]} / {item.get('creator', '')} "
              f"[{license_label(item)}; {notes}] {size}")
        print(f"    {item.get('foreign_landing_url') or item.get('url')}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("kind", choices=["images", "audio"])
    parser.add_argument("query")
    parser.add_argument("--license", help="cc0,by,by-sa,by-nc,... をカンマ区切り")
    parser.add_argument("--license-type", dest="license_type",
                        help="commercial（商用可）, modification（改変可）。両方なら commercial,modification")
    parser.add_argument("--category", help="images: photograph, illustration, digitized_artwork / audio: music, sound_effect など")
    parser.add_argument("--extension", help="mp3, wav, jpg, png, svg など")
    parser.add_argument("--length", help="audio: shortest, short, medium, long")
    parser.add_argument("--aspect-ratio", dest="aspect_ratio", help="images: tall, wide, square")
    parser.add_argument("--size", help="images: small, medium, large")
    parser.add_argument("--source", help="取得元を絞る（freesound, wikimedia など）")
    parser.add_argument("--mature", action="store_true", help="成人向けを含める（既定は除外）")
    parser.add_argument("--page-size", dest="page_size", type=int, default=10)
    parser.add_argument("--page", type=int, default=1)
    parser.add_argument("--format", choices=["table", "json"], default="table")
    parser.add_argument("--download", type=Path, help="このフォルダへ取得する")
    parser.add_argument("--pick", help="取得する番号（例: 1,3）。省略時は全部")
    parser.add_argument("--credits", type=Path, help="取得した素材の表記を追記する Markdown")
    args = parser.parse_args(argv)

    url = build_url(args.kind, args.query, args)
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as error:
        print(f"Openverse API エラー {error.code}: {url}", file=sys.stderr)
        return 1
    except urllib.error.URLError as error:
        print(f"Openverse に接続できません（{error.reason}）。ネットワーク制限なら api.openverse.org の許可が要ります。", file=sys.stderr)
        return 1

    items = [simplify(item) for item in data.get("results", [])]
    if args.format == "json":
        print(json.dumps({"query": args.query, "kind": args.kind, "result_count": data.get("result_count"),
                          "results": items}, ensure_ascii=False, indent=2))
    else:
        print(f"{data.get('result_count', len(items))}件中 {len(items)}件（{args.kind}: {args.query}）")
        print_table(args.kind, items)

    if args.download:
        chosen = items
        if args.pick:
            numbers = {int(n) for n in args.pick.split(",") if n.strip()}
            chosen = [item for index, item in enumerate(items, 1) if index in numbers]
        lines = []
        for item in chosen:
            path = download(item, args.download)
            print(f"取得: {path}", file=sys.stderr)
            lines.append(credit_line(item) + f" → `{path.name}`")
        if args.credits and lines:
            args.credits.parent.mkdir(parents=True, exist_ok=True)
            new = not args.credits.exists()
            with open(args.credits, "a", encoding="utf-8") as handle:
                if new:
                    handle.write("# 素材の出典とライセンス\n\n")
                handle.write("\n".join(lines) + "\n")
            print(f"表記を追記: {args.credits}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
