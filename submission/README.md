# LA-Bench 2025 実験手順生成タスク - 提出物

## 著者情報

- **チーム名**: dakesan
- **メンバー**: Hiroyuki Odake

## 概要

本リポジトリは、LA-Bench 2025の実験手順生成タスクに対する提出物です。自然言語で記述された実験指示を入力として受け取り、実行可能な詳細な実験手順を生成するシステムを実装しています。

本システムは、以下の2つのバージョンを提供しています：

- **Gemini版**: Google Gemini APIを使用（Gemini 3 Pro、Gemini 2.5 Proに対応）
- **GPT版**: OpenAI Responses APIを使用（GPT-5.1、GPT-5に対応）

## ファイル構成

```
.
├── src/single-prompt/
│   ├── baseline-gemini.py      # Gemini版メインスクリプト
│   ├── baseline-gpt5.1.py      # GPT5.1版メインスクリプト
│   └── prompt_builder.py       # プロンプト構築モジュール
├── prompts/
│   ├── system_prompt_v3.md     # システムプロンプト（実験手順生成の要件定義）
│   └── user_prompt_template.md # ユーザープロンプトテンプレート
├── pyproject.toml              # Pythonプロジェクト設定
└── uv.lock                     # 依存関係ロックファイル
```

## セットアップ

### 1. 必要な環境

- Python 3.10以上
- uv（パッケージマネージャー）またはpip

### 2. 依存関係のインストール

```bash
# uvを使用する場合
uv sync

# pipを使用する場合
pip install -r requirements.txt
# または pyproject.tomlから直接インストール
pip install openai pandas pydantic tqdm trafilatura python-dotenv requests google-genai
```

### 3. APIキーの設定

#### Gemini版の場合

```bash
export GEMINI_API_KEY="your-gemini-api-key"
```

#### GPT5.1版の場合

```bash
export OPENAI_API_KEY="your-openai-api-key"
```

## 実行方法

### Gemini版の実行

```bash
python src/single-prompt/baseline-gemini.py
```

デフォルトでは `data/private_test_input.jsonl` を読み込み、`outputs/runs/` に結果を出力します。

**注意**: Gemini 3 Pro、Gemini 2.5 Proに対応しています。使用するモデルはスクリプト内の `MODEL_NAME` 変数で変更できます。

### GPT版の実行

```bash
python src/single-prompt/baseline-gpt5.1.py
```

デフォルトでは `data/private_test_input.jsonl` を読み込み、`outputs/runs/` に結果を出力します。

**注意**: スクリプト名は `baseline-gpt5.1.py` ですが、GPT-5.1、GPT-5に対応しています。使用するモデルはスクリプト内の `MODEL_NAME` 変数で変更できます。

## 主な機能

### 1. 外部プロンプトテンプレートの使用

システムプロンプトとユーザープロンプトを外部ファイル（Markdown形式）から読み込みます。これにより、プロンプトの調整が容易になります。

- `prompts/system_prompt_v3.md`: 実験手順生成の要件定義
  - 完全な定量化（温度、時間、体積の具体的な数値指定）
  - 構造的完全性（パラメータ欠落ゼロ、試薬フローの明示）
  - 実験デザイン（コントロール、再現性の担保）
  - 必要試薬・マテリアルの総量計算と準備ステップ
  - 表記のゆらぎ排除（曖昧な表現の禁止、具体的な記述の要求）

- `prompts/user_prompt_template.md`: 入力データのフォーマット

### 2. 参考文献のWebコンテンツ取得

参考文献に含まれるURLから、Jina AI Reader（https://r.jina.ai/）を使用してWebコンテンツを取得し、プロンプトに含めます。これにより、外部リソースの情報を活用してより正確な手順を生成できます。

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

### 4. 検証とリトライ機能（Gemini版のみ）

生成された手順が以下の制約を満たしているか検証します：

- 手順数が50以下
- 各手順が10文以下
- ステップIDが1から昇順

制約を満たさない場合、自動的にリトライして修正を試みます。

## 出力形式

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

## 設定のカスタマイズ

スクリプト内の以下の変数を変更することで、動作をカスタマイズできます：

### Gemini版 (`baseline-gemini.py`)

```python
MODEL_NAME = "gemini-3-pro-preview"  # 使用するモデル（"gemini-3-pro-preview", "gemini-2.5-pro"に対応）
TEMPERATURE = 1.0                    # 温度パラメータ
JSONL_PATH = "data/private_test_input.jsonl"  # 入力ファイルパス
SYSTEM_PROMPT_PATH = "prompts/system_prompt_v3.md"  # システムプロンプトパス
FETCH_WEB_CONTENT = True            # Webコンテンツ取得の有効/無効
MAX_REFERENCE_LENGTH = 3000         # 参考文献あたりの最大文字数
```

**対応モデル**: Gemini 3 Pro、Gemini 2.5 Proに対応しています。

### GPT版 (`baseline-gpt5.1.py`)

```python
MODEL_NAME = "gpt-5.1"              # 使用するモデル（"gpt-5.1", "gpt-5"に対応）
REASONING_EFFORT = "medium"          # 推論努力レベル（none, minimal, low, medium, high）
JSONL_PATH = "data/private_test_input.jsonl"  # 入力ファイルパス
SYSTEM_PROMPT_PATH = "prompts/system_prompt_v3.md"  # システムプロンプトパス
FETCH_WEB_CONTENT = True            # Webコンテンツ取得の有効/無効
MAX_REFERENCE_LENGTH = 3000         # 参考文献あたりの最大文字数
```

**対応モデル**: GPT-5.1、GPT-5に対応しています。

## 注意事項

1. **APIキー**: 実行前に必ずAPIキーを環境変数に設定してください。

2. **入力ファイル**: デフォルトでは `data/private_test_input.jsonl` を読み込みます。ファイルが存在しない場合は、スクリプト内の `JSONL_PATH` を変更してください。

3. **出力ディレクトリ**: 出力ファイルは `outputs/runs/` に保存されます。ディレクトリが存在しない場合は自動的に作成されます。

4. **Webコンテンツ取得**: `FETCH_WEB_CONTENT = True` の場合、インターネット接続が必要です。参考文献にURLが含まれている場合、そのコンテンツを取得してプロンプトに含めます。

5. **制約**: 生成される手順は以下の制約を満たす必要があります：
   - 手順数: 最大50ステップ
   - 各手順: 最大10文
   - ステップID: 1から昇順

## ライセンス

LA-Bench 2025プロジェクトに準拠

## 参考文献

- LA-Bench 2025: https://github.com/lasa-or-jp/la-bench.git
- Google Gemini API: https://ai.google.dev/
- OpenAI Responses API: https://platform.openai.com/docs/api-reference/responses

