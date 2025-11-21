# LA-Bench 2025: 実験手順生成タスク

自然言語で記述された実験指示を入力として受け取り、実行可能な詳細な実験手順を生成するシステムです。

## 📋 概要

本リポジトリは、LA-Bench 2025の実験手順生成タスクに対する実装です。大規模言語モデル（LLM）を使用して、実験の指示から具体的で実行可能な実験手順を自動生成します。

### 主な特徴

- **複数のLLM対応**: Google Gemini API（Gemini 3 Pro、Gemini 2.5 Pro）に対応
- **外部プロンプトテンプレート**: プロンプトを外部ファイル（Markdown）で管理し、調整が容易
- **参考文献の自動取得**: Web上の参考文献からコンテンツを自動取得して活用
- **構造化出力**: Pydanticモデルを使用したJSON形式の構造化出力
- **検証機能**: 生成された手順の制約チェックと自動リトライ

## 🚀 クイックスタート

### 必要な環境

- Python 3.10以上
- [uv](https://github.com/astral-sh/uv)（推奨）またはpip

### セットアップ

1. **リポジトリのクローン**

```bash
git clone <repository-url>
cd la-bench
```

2. **依存関係のインストール**

```bash
# uvを使用する場合（推奨）
uv sync

# pipを使用する場合
pip install -r requirements.txt
# または
pip install openai pandas pydantic tqdm trafilatura python-dotenv requests google-genai
```

3. **APIキーの設定**

```bash
# Gemini APIを使用する場合
export GEMINI_API_KEY="your-gemini-api-key"

# OpenAI APIを使用する場合（将来の拡張用）
export OPENAI_API_KEY="your-openai-api-key"
```

### 実行方法

```bash
# Gemini版の実行
python src/single-prompt/baseline-gemini.py
```

デフォルトでは `data/private_test_input.jsonl` を読み込み、`outputs/runs/` に結果を出力します。

## 📁 プロジェクト構造

```
la-bench/
├── src/
│   └── single-prompt/          # メイン実装
│       ├── baseline-gemini.py  # Gemini版メインスクリプト
│       └── prompt_builder.py   # プロンプト構築モジュール
├── prompts/                    # プロンプトテンプレート
│   ├── system_prompt_v3.md     # システムプロンプト（実験手順生成の要件定義）
│   └── user_prompt_template.md # ユーザープロンプトテンプレート
├── data/                       # データセット
│   ├── public_test.jsonl       # 公開テストデータ
│   └── private_test_input.jsonl # プライベートテストデータ
├── scripts/                    # ユーティリティスクリプト
├── tests/                      # テストファイル
├── docs/                       # ドキュメント
├── outputs/                    # 出力結果
│   └── runs/                   # 実行結果（JSONL形式）
├── workdir/                    # 作業ディレクトリ（開発用）
├── submission/                 # 提出用ファイル
├── tools/                      # ツール類
├── archives/                   # アーカイブ
├── pyproject.toml             # プロジェクト設定
└── README.md                   # このファイル
```

## 🔧 主な機能

### 1. 外部プロンプトテンプレート

システムプロンプトとユーザープロンプトを外部ファイル（Markdown形式）から読み込みます。これにより、プロンプトの調整が容易になります。

- `prompts/system_prompt_v3.md`: 実験手順生成の要件定義
  - 完全な定量化（温度、時間、体積の具体的な数値指定）
  - 構造的完全性（パラメータ欠落ゼロ、試薬フローの明示）
  - 実験デザイン（コントロール、再現性の担保）
  - 必要試薬・マテリアルの総量計算と準備ステップ
  - 表記のゆらぎ排除（曖昧な表現の禁止、具体的な記述の要求）

- `prompts/user_prompt_template.md`: 入力データのフォーマット

### 2. 参考文献のWebコンテンツ取得

参考文献に含まれるURLから、[Jina AI Reader](https://r.jina.ai/)を使用してWebコンテンツを取得し、プロンプトに含めます。これにより、外部リソースの情報を活用してより正確な手順を生成できます。

### 3. 構造化出力

Pydanticモデルを使用して、JSON形式の構造化出力を生成します。出力は以下の形式です：

```json
{
  "procedure_steps": [
    {
      "id": 1,
      "text": "実験手順の詳細な説明..."
    },
    ...
  ]
}
```

### 4. 検証とリトライ機能

生成された手順が以下の制約を満たしているか検証します：

- 手順数が50以下
- 各手順が10文以下
- ステップIDが1から昇順

制約を満たさない場合、自動的にリトライして修正を試みます。

## ⚙️ 設定のカスタマイズ

スクリプト内の以下の変数を変更することで、動作をカスタマイズできます：

### Gemini版 (`src/single-prompt/baseline-gemini.py`)

```python
MODEL_NAME = "gemini-3-pro-preview"  # 使用するモデル
TEMPERATURE = 1.0                    # 温度パラメータ
JSONL_PATH = "data/private_test_input.jsonl"  # 入力ファイルパス
SYSTEM_PROMPT_PATH = "prompts/system_prompt_v3.md"  # システムプロンプトパス
FETCH_WEB_CONTENT = True            # Webコンテンツ取得の有効/無効
MAX_REFERENCE_LENGTH = 3000         # 参考文献あたりの最大文字数
```

**対応モデル**: 
- `gemini-3-pro-preview` (Gemini 3 Pro)
- `gemini-2.5-pro` (Gemini 2.5 Pro)

## 📊 出力形式

出力はJSONL形式で保存されます。各行は以下の形式です：

```json
{
  "id": "sample_id",
  "output": {
    "procedure_steps": [
      {
        "id": 1,
        "text": "実験手順の詳細な説明..."
      },
      ...
    ]
  }
}
```

出力ファイルは `outputs/runs/` ディレクトリに、タイムスタンプ付きのファイル名で保存されます。

## 🧪 テスト

```bash
# すべてのテストを実行
pytest

# 特定のテストファイルを実行
pytest tests/test_validation.py

# カバレッジ付きで実行
pytest --cov=src tests/
```

## 📝 開発

### コードフォーマット

```bash
# Blackでフォーマット
black src/ tests/

# Ruffでリント
ruff check src/ tests/
```

### 依存関係の管理

```bash
# 新しい依存関係を追加
uv add <package-name>

# 開発依存関係を追加
uv add --dev <package-name>

# 依存関係を更新
uv sync
```

## 📚 ドキュメント

詳細なドキュメントは `docs/` ディレクトリにあります：

- `docs/PROJECT_STRUCTURE.md`: プロジェクト構造の詳細
- `docs/DIRECTORY_STRUCTURE.md`: ディレクトリ構造の標準化
- `docs/REQUIREMENTS.md`: 要件定義
- `docs/PROMPT_ENHANCEMENTS.md`: プロンプト改善の記録

## ⚠️ 注意事項

1. **APIキー**: 実行前に必ずAPIキーを環境変数に設定してください。

2. **入力ファイル**: デフォルトでは `data/private_test_input.jsonl` を読み込みます。ファイルが存在しない場合は、スクリプト内の `JSONL_PATH` を変更してください。

3. **出力ディレクトリ**: 出力ファイルは `outputs/runs/` に保存されます。ディレクトリが存在しない場合は自動的に作成されます。

4. **Webコンテンツ取得**: `FETCH_WEB_CONTENT = True` の場合、インターネット接続が必要です。参考文献にURLが含まれている場合、そのコンテンツを取得してプロンプトに含めます。

5. **制約**: 生成される手順は以下の制約を満たす必要があります：
   - 手順数: 最大50ステップ
   - 各手順: 最大10文
   - ステップID: 1から昇順

## 🤝 貢献

このプロジェクトはLA-Bench 2025の提出物です。問題や改善提案がある場合は、Issueを作成してください。

## 📄 ライセンス

LA-Bench 2025プロジェクトに準拠

## 🔗 参考文献

- [LA-Bench 2025](https://github.com/lasa-or-jp/la-bench.git)
- [Google Gemini API](https://ai.google.dev/)
- [Jina AI Reader](https://r.jina.ai/)
