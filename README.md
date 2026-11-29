# Agent Skills & Plugins

> AIにコードを「書かせる」だけでなく、AIエージェントと規律をもって開発・学習・知識整理・解説コンテンツづくりをするための、Agent SkillsとPluginのコレクション。

全体ポートフォリオ: [AI Agent Engineering Portfolio](https://github.com/nob-git-dev/ai-agent-portfolio)

このリポジトリは、各スキルを `skills/<skill-name>/` の1フォルダ単位で公開し、関連するスキル群を `plugins/<plugin-name>/` にまとめて提供します。すべてのスキルは [Agent Skills specification](https://agentskills.io/specification) に沿った `SKILL.md` を持ち、1つずつでもプラグイン単位でも導入できます。

特定のマシンやローカル環境を整備するスキルは含めていません。ホームディレクトリ、ポート、モデル、サービス構成など、利用者固有の環境を前提にしない構成です。

## AIが最初に読む入口

依頼に合うスキルは [スキル選択ガイド](SKILLS.md) で選びます。機械処理用の一覧は [skills-index.json](skills-index.json)、AIへの共通指示は [AGENTS.md](AGENTS.md) です。選んだSKILL.mdを読み、必要な参照資料だけを開いてください。

[他のAIでの利用方法](docs/using-with-other-agents.md) に、フォルダ一式の使い方、UI設計と実装の分担、統合版の生成方法をまとめています。

## 収録内容

### Software delivery

| Skill | Purpose |
|---|---|
| [sdlc](skills/sdlc/) | リスクに応じて仕様・設計・実装・レビュー・デプロイを統制する |
| [spec](skills/spec/) | 目的、振る舞い、受け入れ条件、固定要件を仕様へ落とす |
| [architect](skills/architect/) | 境界、依存方向、影響範囲、ADRを設計する |
| [ddd](skills/ddd/) | ユビキタス言語、コンテキスト、集約を設計する |
| [test-contract](skills/test-contract/) | 高リスク変更で、RequirementからObservable、Evidence、Proof Obligationを実装前に固定する |
| [tdd](skills/tdd/) | 受け入れ条件（高リスク変更ではTest Contract）から、失敗を確認したテストを先に置いて実装する |
| [design-ui-from-patterns](skills/design-ui-from-patterns/) | 24の設計パターンと具体的な事例から、目的に合うUIの設計・レビューを行う |
| [ui](skills/ui/) | UI/UX、React、アクセシビリティ、操作検証を扱う |
| [review](skills/review/) | 正確性、セキュリティ、性能、保守性、テストをレビューする |
| [security](skills/security/) | 脅威、アクセス制御、依存関係、シークレット、濫用を検証する |
| [deploy](skills/deploy/) | 段階リリース、ヘルスチェック、中断、ロールバックを設計・実行する |
| [observe](skills/observe/) | ログ、メトリクス、トレース、アラートを設計する |
| [sre](skills/sre/) | SLI/SLO、エラーバジェット、障害対応、トイルを扱う |
| [refactor](skills/refactor/) | 振る舞いを保ちながらコード構造を改善する |

### Agent learning

| Skill | Purpose |
|---|---|
| [topic-handoff](skills/topic-handoff/) | 会話の全話題または指定した話題から、別のAIで再開するためのプロンプトを作る |
| [post-project-learning-engine](skills/post-project-learning-engine/) | 完了案件から次回の行動ルール候補を抽出する |
| [skill-proposal-engine](skills/skill-proposal-engine/) | 複数の学習候補を評価し、適切な反映先とSkill Patchを提案する |
| [skill-regression-checker](skills/skill-regression-checker/) | Skill Patchの回帰、矛盾、過剰一般化、副作用を検査する |

### Content creation

| Skill | Purpose |
|---|---|
| [explainer-script](skills/explainer-script/) | 見出しの常識を一次資料で崩して謎を作り、問いの連鎖・数字の換算・たとえ1系統・自己反転・持論で、解説動画の台本や解説記事を書く |

### Knowledge workflows

| Plugin | Purpose |
|---|---|
| [knowledge-workflows](plugins/knowledge-workflows/) | 日本語の要約、根拠に基づく執筆、編集、ビジネス文書化、対話型学習を8つのスキルとしてまとめて提供する |

収録スキルは `make-clear-summary`、`make-1-3-1-summary`、`summarize`、`write-from-evidence`、`write-clear-business-docs`、`edit-speech-transcripts`、`edit-with-editing-engineering`、`learn-quiz` です。

既存利用者との互換性のため、[edit-speech-transcripts](skills/edit-speech-transcripts/)、[edit-with-editing-engineering](skills/edit-with-editing-engineering/)、[write-clear-business-docs](skills/write-clear-business-docs/) は個別スキル版も残しています。

### Video production

| Plugin | Purpose |
|---|---|
| [video-production](plugins/video-production/) | 素材探し、動きの設計、図解・3D、字幕、書き出しまで、動画制作の20個の道具を役割ごとの6スキルにまとめて提供する |

収録スキルは `video-pipeline`（入口）、`media-assets-audio`（Openverse・librosa・WhisperX）、`motion-animation`（motion-design-skill・Motion・GSAP・Lottie）、`diagram-lineart`（hairline・anatomy・anatomy-reveal）、`web-3d-physics`（Blender・three.js・react-three-rapier・react-postprocessing・three.quarks・Tweakpane）、`video-assembly`（Remotion・Remotion Skills・Manim・FFmpeg）です。macOS、Linux ARM64のGPU機、クラウドのコンテナそれぞれの注意を含みます。

### LLM evaluation

| Skill | Purpose |
|---|---|
| [jlmb](skills/jlmb/) | Japanese LLM Benchmarkを安全かつ再現可能に実行・比較する |

合計23個の独立スキルと、8スキルを収録した `knowledge-workflows`、6スキルを収録した `video-production` の2個のプラグインです。

UI設計の [統合版](dist/design-ui-from-patterns.md) と [校正版原稿付き統合版](dist/design-ui-from-patterns-with-source.md) も用意しています。スキルを読み分けられないAIへ指示・資料として渡せます。正本は [スキルのフォルダ](skills/design-ui-from-patterns/) です。

## 設計方針

- **1 skill = 1 directory**: 必要なスキルだけを個別に取得・更新できる
- **Plugin as a bundle**: 関連するスキル群は、1つのプラグインとしてまとめて導入できる
- **Portable core**: 特定エージェント製品のコマンド、フック、サブエージェント構文を必須にしない
- **Safe by default**: コミット、デプロイ、破壊的操作、外部書き込みを暗黙に実行しない
- **Evidence over memory**: 変わり得る環境情報は、記憶ではなく現在の設定と観測で確認する
- **Progressive disclosure**: 長い基準、テンプレート、スクリプトは各スキルの `references/`、`assets/`、`scripts/` に分ける

## インストール

### Video Productionプラグイン（Claude Code）

```bash
claude plugin marketplace add nob-git-dev/agent-skills
claude plugin install video-production@nob-agent-skills
```

Claude Code の中からは `/plugin install video-production --marketplace nob-git-dev/agent-skills` でも入ります。クラウドのセッション（Claude Code on the web）で使う設定と Codex での導入は [プラグインのREADME](plugins/video-production/README.md#インストール) を見てください。

### Knowledge Workflowsプラグイン

Codexのリポジトリ・マーケットプレイスとして登録し、プラグインを追加します。

```bash
codex plugin marketplace add nob-git-dev/agent-skills --ref main
codex plugin add knowledge-workflows@agent-skills
```

インストール後にChatGPTデスクトップアプリを再起動し、プラグインを有効にしてください。構成は [OpenAIのプラグイン・パッケージ仕様](https://developers.openai.com/plugins/build/plugins) に準拠しています。

### 個別スキル

まずリポジトリを取得します。

```bash
git clone https://github.com/nob-git-dev/agent-skills.git
cd agent-skills
```

利用するクライアントのスキル導入方法に従い、必要な `skills/<skill-name>/` ディレクトリだけを登録またはコピーしてください。フォルダ名を変える場合は、`SKILL.md` の `name` も同じ名前に合わせます。

例として、Gitの sparse-checkout なら1スキルだけ取得できます。

```bash
git clone --filter=blob:none --no-checkout https://github.com/nob-git-dev/agent-skills.git
cd agent-skills
git sparse-checkout init --cone
git sparse-checkout set skills/security
git checkout main
```

クライアントが `agents/openai.yaml` を使わない場合、そのファイルは無視して構いません。ポータブルな指示本体は `SKILL.md` です。

### チャットアプリで使う

- **Claude のアプリ（Web・デスクトップ・スマートフォン）**: 設定の「機能」→「スキル」で、[dist](dist/) にある `<skill>.zip` をアップロードします。以後、どのチャットでも依頼の内容に合わせて自動で読み込まれます。現在 zip を用意しているのは `explainer-script` です。
- **スキルを登録できないチャット（ChatGPT の通常チャット・プロジェクトの指示欄など）**: [dist](dist/) にある `<skill>.md`（参照資料まで1ファイルにまとめた統合版）を、プロジェクトの指示や添付ファイルとして渡します。
- 統合版と zip は `python3 scripts/export_skill_bundle.py <skill-name>` で作り直せます。手で直さず、元のフォルダを直してから再生成してください。

## SkillとPluginの違い

Skillは、1つの仕事を行うための独立した指示・参照資料・スクリプトです。Pluginは、複数のSkillやツールをまとめて配布するためのパッケージです。

このリポジトリでは再利用しやすいSkillを1つずつ公開するとともに、関連するスキル群を `knowledge-workflows` Pluginとして束ねています。

## 安全性

スキルはエージェントの判断を支援しますが、実行環境の権限規則やユーザー承認を置き換えません。特に、削除、データ移行、本番変更、外部送信、長時間の資源占有では、対象・影響・可逆性を確認してください。

JLMBの補助スクリプトはローカルのループバックアドレスを既定とし、APIキーを環境変数から読みます。実行前にコードと依存関係を確認してください。

## 変更履歴

スキルの振る舞いが変わる変更と、その理由は [CHANGELOG.md](CHANGELOG.md) に記録しています。

## ライセンス

個人・研究・非営利利用は [CC BY-NC-SA 4.0](LICENSE) です。営利企業内での利用や商用サービスへの組み込みは [Commercial License](LICENSE-COMMERCIAL.md) を確認してください。
