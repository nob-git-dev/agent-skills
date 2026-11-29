# WhisperX

WhisperX は、faster-whisper（CTranslate2）で文字起こしをし、音素認識のモデルで単語ごとの時刻を合わせ直し（アラインメント）、pyannote で話者を分ける道具です。配布元: github.com/m-bain/whisperX。オプションは版で変わるので `whisperx --help` で確かめます。

## 入れずに動かす（uv）

```bash
uvx --python 3.12 whisperx --help
```

`uvx` はプロジェクトに依存を残さず、一時的な環境で動かします。何度も使うなら `uv tool install --python 3.12 whisperx`。対応する Python の版は WhisperX の版で変わります。入らなければ `--python 3.11` を試します。

## 文字起こし

```bash
# 音だけを 16kHz モノラルに（どの形式の動画からでも）
ffmpeg -i input.mp4 -vn -ac 1 -ar 16000 voice.wav

# CPU（Mac、ARM64 Linux、GPU のない機械）
uvx --python 3.12 whisperx voice.wav --model large-v3 --language ja \
  --device cpu --compute_type int8 --output_format all --output_dir out

# NVIDIA GPU（x86_64 で CUDA 版が入る機械）
uvx --python 3.12 whisperx voice.wav --model large-v3 --language ja \
  --device cuda --compute_type float16 --batch_size 16 --output_format all --output_dir out
```

- `--language` を指定すると、言語の自動判定のぶれがなくなり、日本語のアラインメント用モデルが選ばれる
- 速さが要るなら `--model large-v3-turbo`（精度は少し下がる）。試しは `--model small`
- `--output_format all` で json・srt・vtt・txt・tsv がそろう。単語の時刻は json にだけある
- 数字や記号はアラインメントで時刻が付かないことがある。`whisperx_to_captions.py` が前後の語から補う
- 日本語は空白で区切られないため、「単語」は文字や短い語のかたまりになる

## 話者分離

```bash
export HF_TOKEN=...   # ユーザー自身が設定する。チャットに貼ってもらわない
uvx --python 3.12 whisperx voice.wav --model large-v3 --language ja --device cpu --compute_type int8 \
  --diarize --hf_token "$HF_TOKEN" --min_speakers 2 --max_speakers 2 --output_format json --output_dir out
```

- pyannote の話者分離モデルは Hugging Face で利用条件に同意したアカウントのトークンが要る（どのモデルかは WhisperX の README を確認）
- 結果の各語に `speaker`（SPEAKER_00 など）が付く。名前への置き換えは人が確かめてから

## 機械ごとの注意

| 機械 | 状況 |
|---|---|
| macOS（Apple Silicon） | CPU（int8）で動く。Apple の GPU には対応していない |
| Linux x86_64 + NVIDIA | CUDA 版の CTranslate2 が PyPI から入る |
| Linux ARM64 + NVIDIA（GB10 など） | PyPI の aarch64 向け CTranslate2 は CPU 版（2026年11月時点の調査）。GPU で動かすには CTranslate2 をソースからビルドしたコンテナが要る。同じ機械に GPU 版の faster-whisper サービスがあれば、その単語タイムスタンプ付き JSON を `whisperx_to_captions.py` に渡す（アラインメントはしないので、時刻の精度は WhisperX より粗い） |
| クラウドのコンテナ | Hugging Face（モデル）と PyPI への接続が要る。CPU なので長い音声は時間がかかる |

## 時間の目安
CPU で large-v3 を int8 で動かすと、音声の長さと同じかそれ以上かかることがあります。10分を超える音声では、先に `--model small` で数分だけ試し、時間を測ってからユーザーに見込みを伝えます。
