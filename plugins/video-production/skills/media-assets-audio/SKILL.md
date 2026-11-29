---
name: media-assets-audio
description: 動画の素材と音を用意する。Openverseで自由に使えるCCライセンスの画像・効果音・音楽を探してライセンス表記を残し、librosaで曲のテンポと拍を解析して映像のカットをビートに合わせ、WhisperX（または単語タイムスタンプ付きのfaster-whisper）でナレーションを文字起こしして単語ごとの時刻付き字幕や話者分けの書き起こしを作る。「フリー素材を探して」「CCライセンスの効果音」「BGMのビートに合わせてカット」「テンポを測って」「しゃべりに合わせて字幕を出したい」「話者を分けて書き起こし」「SRTを作って」と言われたら使う。文字起こしの文章を校正するだけなら edit-speech-transcripts を使う。
---

# media-assets-audio — 素材と音

音は映像より先に確定させます。BGM のビートがカットの位置を、ナレーションの単語の時刻が字幕とテロップの出る瞬間を決めるためです。

## 1. 素材を探す（Openverse）

[scripts/openverse_search.py](scripts/openverse_search.py) は標準ライブラリだけで動きます。API キーは要りません（匿名は回数制限あり。429 が返ったら待つ）。

```bash
python3 scripts/openverse_search.py audio "whoosh" --category sound_effect --license-type commercial,modification
python3 scripts/openverse_search.py images "city night" --license cc0,by --aspect-ratio wide
python3 scripts/openverse_search.py audio "lofi piano" --category music --length medium --format json
# 選んだ番号だけ取得し、表記を credits.md に追記
python3 scripts/openverse_search.py audio "whoosh" --license cc0 --download assets/sfx --pick 1,3 --credits assets/credits.md
```

- 取得はユーザーが選んでから。検索結果をそのまま全部落とさない
- 結果の `license` を必ず見る。表の右に「表記が必要」「非営利のみ」「改変禁止」を出す
  - CC0・PDM: 表記は不要（書いておくと親切）
  - BY: 作者・作品名・ライセンス・出典の表記が必要
  - NC: 収益化する動画・仕事の動画では使わない
  - ND: 切り出し・加工・BGMとして編集する使い方に注意。迷ったら使わない
  - SA: 作った動画も同じライセンスで公開する必要がある
- 商用・改変を前提にするなら `--license-type commercial,modification` で絞る
- Openverse は他サイト（Freesound、Wikimedia など）の作品の索引です。ライセンスの最終確認は `foreign_landing_url`（元のページ）で行う
- 表記は `credits.md` に残し、動画の説明欄や最後のクレジットに使う

接続できないときは、ネットワーク制限で `api.openverse.org` が許可されていない可能性があります。ユーザーに伝えます。

## 2. 拍を解析する（librosa）

[scripts/beats.py](scripts/beats.py) は PEP 723 のインライン依存つきです。`uv run` が librosa を一時的な環境に入れて動かします（システムの Python には入れない）。

```bash
uv run scripts/beats.py assets/bgm.mp3 --fps 30 --out analysis/beats.json
```

出力の `beats`（拍）、`downbeats`（小節の頭の推定）、`onsets`（音の立ち上がり）に、秒とフレーム番号が入っています。

- fps は動画と同じにする。違うと少しずつずれる
- カットは小節の頭か2拍ごと、強調（ズーム・フラッシュ）は拍かドラムの立ち上がり（`onsets` の strength が大きいもの）に合わせる
- 曲の頭に弱起があると `downbeats` がずれる。`--offset-beats 1` などで合わせ、Studio で聞いて確かめる
- 拍の検出は曲によって半分・倍のテンポになることがある。`tempo` を聞いた感じと比べる

## 3. 文字起こしと単語の時刻（WhisperX）

詳しくは [references/whisperx.md](references/whisperx.md)。要点:

```bash
ffmpeg -i narration.mp4 -vn -ac 1 -ar 16000 analysis/voice.wav
uvx --python 3.12 whisperx analysis/voice.wav --model large-v3 --language ja \
    --device cpu --compute_type int8 --output_format json --output_dir analysis
python3 scripts/whisperx_to_captions.py analysis/voice.json --out analysis/captions.json --srt analysis/captions.srt
```

- 初回はモデルのダウンロード（数GB）がある。始める前に伝える
- 話者分離（`--diarize`）は Hugging Face のトークンと、pyannote のモデルの利用条件への同意が要る。トークンは環境変数で渡し、コマンドやファイルに書かない
- 同じ機械に単語タイムスタンプを出せる faster-whisper のサービスがあれば、その JSON をそのまま変換できる（GPU がある ARM64 機では、こちらのほうが速いことが多い）
- 固有名詞・専門用語は `--initial_prompt "用語1、用語2"` や `--hotwords` で認識を助けられる。誤認識は字幕にする前に直す。全文を校正するなら edit-speech-transcripts スキルを使う。直すときは時刻を変えない

`captions.json` は Remotion の `@remotion/captions` の `Caption` 型です（video-assembly の remotion.md「字幕」）。SRT は FFmpeg での焼き込みや YouTube へのアップロードに使えます。

## 4. 渡すもの
- `assets/`（素材）と `assets/credits.md`（出典・作者・ライセンス・注意）
- `analysis/beats.json`、`analysis/captions.json`、`analysis/captions.srt`
- 確かめたこと（例: 拍を聞いて確かめた、字幕の固有名詞を直した）と、確かめていないこと
