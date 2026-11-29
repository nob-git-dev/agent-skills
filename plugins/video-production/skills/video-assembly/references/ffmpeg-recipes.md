# FFmpeg のよく使う形

元のファイルは上書きしません。出力は `out/` に別名で書きます。`-y` は出力の上書きを確認なしで許すので、出力先が新しい名前のときだけ付けます。

## 確かめる

```bash
ffprobe -v error -show_entries format=duration:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels -of compact in.mp4
ffmpeg -ss 5 -i in.mp4 -frames:v 1 out/check_5s.png                      # 5秒目の静止画
ffmpeg -i in.mp4 -vf "fps=1/5,scale=480:-1,tile=4x3" -frames:v 1 out/contact.png   # 5秒ごとの一覧
```

## 変換・圧縮

```bash
# Web・SNS 向けの H.264（ほぼどこでも再生できる）
ffmpeg -i in.mov -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart out/web.mp4

# 小さくしたい（H.265。古い機器では再生できないことがある）
ffmpeg -i in.mp4 -c:v libx265 -crf 26 -tag:v hvc1 -c:a copy out/small.mp4
```

`-crf` は小さいほど高画質・大きいファイル（H.264 で 18〜23 が目安）。

## 切り出し

```bash
ffmpeg -ss 00:00:10 -to 00:00:25 -i in.mp4 -c:v libx264 -crf 18 -c:a aac out/clip.mp4   # 正確（再エンコード）
ffmpeg -ss 00:00:10 -to 00:00:25 -i in.mp4 -c copy out/clip_fast.mp4                      # 速いがキーフレームでずれる
```

## 結合

同じコーデック・解像度・fps のとき:

```bash
printf "file '%s'\n" part1.mp4 part2.mp4 part3.mp4 > out/list.txt
ffmpeg -f concat -safe 0 -i out/list.txt -c copy out/joined.mp4
```

形式がそろっていないとき（再エンコードしてつなぐ）:

```bash
ffmpeg -i a.mp4 -i b.mp4 -filter_complex \
  "[0:v]scale=1920:1080,fps=30,setsar=1[v0];[1:v]scale=1920:1080,fps=30,setsar=1[v1];[v0][0:a][v1][1:a]concat=n=2:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" -c:v libx264 -crf 18 -c:a aac out/joined.mp4
```

## 縦横の変換

```bash
# 横 16:9 → 縦 9:16（中央を切り抜く）
ffmpeg -i in.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920" -c:a copy out/vertical.mp4
# 横 16:9 → 縦 9:16（全体を入れて上下をぼかした背景で埋める）
ffmpeg -i in.mp4 -filter_complex \
  "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=20[bg];[0:v]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2" \
  -c:a copy out/vertical_blur.mp4
```

## 音

```bash
ffmpeg -i video.mp4 -i bgm.mp3 -map 0:v -map 1:a -c:v copy -c:a aac -shortest out/with_bgm.mp4    # 音を差し替え
ffmpeg -i video.mp4 -i bgm.mp3 -filter_complex "[1:a]volume=0.25[b];[0:a][b]amix=inputs=2:duration=first[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac out/mixed.mp4                                          # ナレーションにBGMを薄く足す
ffmpeg -i in.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:v copy out/loud.mp4                       # 配信向けの音量（-14 LUFS）
ffmpeg -i in.mp4 -vn -ac 1 -ar 16000 out/voice16k.wav                                           # 文字起こし用に音だけ取り出す
ffmpeg -i bgm.mp3 -af "afade=t=in:d=1,afade=t=out:st=28:d=2" out/bgm_fade.mp3                   # フェードイン・アウト
```

## 字幕

```bash
# 焼き込み（日本語フォントを指定）
ffmpeg -i in.mp4 -vf "subtitles=captions.srt:force_style='FontName=Noto Sans CJK JP,FontSize=22,Outline=2'" -c:a copy out/subbed.mp4
# 字幕トラックとして入れる（再生側で切り替えられる）
ffmpeg -i in.mp4 -i captions.srt -c copy -c:s mov_text -metadata:s:s:0 language=jpn out/softsub.mp4
```

## 連番画像から動画

```bash
ffmpeg -framerate 30 -i render/frame_%04d.png -c:v libx264 -crf 18 -pix_fmt yuv420p out/render.mp4
ffmpeg -framerate 30 -i render/frame_%04d.png -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le out/render_alpha.mov   # 透過を残す
```

Blender の連番が 1 から始まるときは `-start_number 1` を付けます。

## GIF（SNS・資料用）

```bash
ffmpeg -i in.mp4 -vf "fps=15,scale=720:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse" out/anim.gif
```
