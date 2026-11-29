# Video Production

動画を作る工程を役割ごとの6スキルにまとめたプラグインです。素材探しから、動きの設計、図解・3D、字幕付け、書き出しまでを AI に任せる流れにします。Claude Code（Mac・Linux・クラウド）と Codex で使えます。

## 収録スキル

| Skill | 役割 | 道具 |
|---|---|---|
| `video-pipeline` | 入口。工程と道具を選び、機械を確かめ、作業場を組む | 20個すべての案内、環境確認と他者スキル取得のスクリプト |
| `media-assets-audio` | 素材と音 | Openverse、librosa、WhisperX |
| `motion-animation` | 動きのデザインとアニメーション | motion-design-skill、Motion、GSAP、Lottie |
| `diagram-lineart` | 図解と線画 | hairline、anatomy、anatomy-reveal |
| `web-3d-physics` | 3Dと物理演出 | Blender、three.js、react-three-rapier、react-postprocessing、three.quarks、Tweakpane |
| `video-assembly` | 組み立てと書き出し | Remotion、Remotion Skills、Manim、FFmpeg |

20個の道具の配布元・ライセンス・導入方法は [video-pipeline/references/tool-map.md](skills/video-pipeline/references/tool-map.md) にあります。

### 付属スクリプト

| スクリプト | すること | 必要なもの |
|---|---|---|
| `video-pipeline/scripts/check_env.sh` | この機械で使える道具と注意点を表示（何も入れない） | bash |
| `video-pipeline/scripts/install_upstream_skills.sh` | motion-design・hairline・anatomy・anatomy-reveal・Remotion Skills を取得（`--yes` のときだけ） | git |
| `media-assets-audio/scripts/openverse_search.py` | CC素材の検索、取得、ライセンス表記の追記 | Python 3.9+（標準ライブラリのみ） |
| `media-assets-audio/scripts/beats.py` | テンポ・拍・音の立ち上がりをフレーム番号つきで出す | uv（librosa を一時環境に入れる） |
| `media-assets-audio/scripts/whisperx_to_captions.py` | WhisperX / faster-whisper の JSON を Remotion の Caption と SRT に変換 | Python 3.9+（標準ライブラリのみ） |
| `web-3d-physics/scripts/bake_physics.mjs` | Rapier で物理を先に計算し、フレームごとの位置と回転の JSON にする | Node 18+、`@dimforge/rapier3d-compat` |
| `diagram-lineart/scripts/record_page.mjs` | 動く図の HTML を録画して MP4 にする | Node 18+、playwright（-core）、ffmpeg |

他者が配布しているスキル（motion-design-skill、hairline、anatomy、anatomy-reveal、Remotion Skills）の本文は収録していません。必要になったときに配布元から取得します。

## インストール

### Claude Code（Mac・GX10などのLinux・手元の機械）

ターミナルで:

```bash
claude plugin marketplace add nob-git-dev/agent-skills
claude plugin install video-production@nob-agent-skills
```

Claude Code の中で:

```text
/plugin install video-production --marketplace nob-git-dev/agent-skills
```

ユーザー単位で入るため、その機械のどのプロジェクトのセッションでも使えます。既に開いているセッションでは、セッションを開き直すと読み込まれます。更新は `claude plugin marketplace update nob-agent-skills`。

### Claude Code on the web（クラウドのセッション）

クラウドのセッションは毎回新しいコンテナで始まるため、使うリポジトリの `.claude/settings.json` に書いておきます。

```json
{
  "extraKnownMarketplaces": {
    "nob-agent-skills": {
      "source": { "source": "github", "repo": "nob-git-dev/agent-skills" }
    }
  },
  "enabledPlugins": {
    "video-production@nob-agent-skills": true
  }
}
```

GitHub から取得するのは既定のブランチ（main）です。

### Codex

```bash
codex plugin marketplace add nob-git-dev/agent-skills --ref main
codex plugin add video-production@agent-skills
```

### プラグインの仕組みがないエージェント

スキルのフォルダをそのままコピーします（SKILL.md だけでなくフォルダごと）。

```bash
git clone https://github.com/nob-git-dev/agent-skills.git
cp -R agent-skills/plugins/video-production/skills/* ~/.claude/skills/
```

## 呼び出し例

```text
/video-production:video-pipeline 「GPUのメモリ帯域」の解説動画を16:9・60秒・字幕付きで作りたい
/video-production:media-assets-audio このBGMのビートを解析して
/video-production:video-assembly このRemotionプロジェクトを1080pで書き出して
```

名前を出さなくても、依頼の内容が説明に合えば自動で読み込まれます。

## 動作確認

クラウドの x86_64 コンテナで次を確かめました（2026-11-29）。ARM64 の機械（GX10）と Mac では未実行です。

- `claude plugin validate` が通り、別の HOME で marketplace の追加とインストールをして、6スキルが `video-production:*` として認識される
- `check_env.sh`、`install_upstream_skills.sh --yes all`（5つの配布元から取得）
- `beats.py`（120 BPM のクリック音で tempo 120.19）、`whisperx_to_captions.py`、`bake_physics.mjs`（同じ入力で同じ出力）、`record_page.mjs`
- `openverse_search.py` は、このコンテナのネットワーク制限で api.openverse.org に接続できず、実際の API では未確認（テストは応答の加工部分のみ）
- WhisperX、Remotion、Manim、Blender の実際の書き出しは未実行
