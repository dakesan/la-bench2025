# LA-Bench 2025 - Enhanced Prompt Templates

このディレクトリには、LA-Bench 2025の実験手順生成タスク用の外部プロンプトテンプレートが含まれています。

## ファイル構成

```
prompts/
├── README.md                    # このファイル
├── system_prompt.md             # システムプロンプト（実験手順生成の要件定義）
└── user_prompt_template.md      # ユーザープロンプトテンプレート（入力データのフォーマット）
```

## 主な改善点

### 1. セーフアラインメント対策

system_prompt.mdには、以下のコンテキストが含まれています：

- これはアカデミックな研究目的の思考実験である
- 安全性と再現性の向上が目的である
- 研究倫理ガイドラインに則った計画立案である

これにより、モデルが過度に安全側に振れることを防ぎます。

### 2. 数値の明示要求

すべての実験条件において定量的な指定を要求：

- ✅ **良い例**: 「恒温槽を37.0 ± 0.5°Cに設定」
- ❌ **悪い例**: 「適切な温度に設定」

要求される定量化：
- 温度、体積、濃度、時間、遠心条件、pH、湿度、光条件など

### 3. 時系列的順序と準備ステップ

実験手順の論理的な構成を要求：

#### 推奨される手順構成

1. **事前準備（Setup）**
   - 機器の予熱・冷却（例: 「恒温槽を37.0 ± 0.5°Cに設定し、30分以上予熱する」）
   - 試薬の平衡化（例: 「使用する試薬を室温（20–25°C）に30分間放置」）
   - 機器のキャリブレーション
   - ワークスペースの準備

2. **試薬調製（Preparation）**
   - マスターミックスの調製
   - 希釈液の調製
   - 標準液の調製

3. **サンプル処理（Sample Processing）**
   - サンプルへの実験操作

4. **インキュベーション/反応（Incubation/Reaction）**
   - 時間依存的な反応

5. **測定/検出（Measurement/Detection）**
   - データ取得

6. **後処理（Post-processing）**
   - データ解析、試料保存、清掃

### 4. 実験デザインの完全性

- コントロール設定（陰性/陽性コントロール、ブランク）
- サンプル数の統計的考慮（n ≥ 3推奨）
- Technical replicatesとbiological replicatesの区別
- ランダム化によるバイアス低減

### 5. 再現性の担保

- マスターミックスの使用によるピペッティング誤差低減
- 標準化された手順
- トレーサビリティ（ロット番号、機器、日時の記録）
- 品質管理（コントロールによる妥当性確認）

### 6. 操作の論理的説明

各ステップに含めるべき要素：

- 操作の目的
- 化学的・生物学的根拠
- 条件設定の理論的背景
- 予想される結果

### 7. 参考文献のWebフェッチ（Jina AI Reader使用）

`prompt_builder.py`は、参考文献中のURLを自動的に検出し、**Jina AI Reader**（https://r.jina.ai/）を使用してWebコンテンツをMarkdown形式で取得し、プロンプトに含めます。

**特徴:**
- URLの先頭に`https://r.jina.ai/`を付加することで、WebページをクリーンなMarkdownに変換
- JavaScript不要、HTMLパース不要で高速
- 依存パッケージは`requests`のみ（beautifulsoup4不要）

## プロンプトのカスタマイズ

### system_prompt.mdの編集

実験の要件や評価基準を変更したい場合は、`system_prompt.md`を編集してください。

### user_prompt_template.mdの編集

入力データのフォーマットを変更したい場合は、`user_prompt_template.md`を編集してください。
テンプレート変数（`{instruction}`など）を使用できます。

### 設定の変更

スクリプト内の設定を変更することで、プロンプトの動作をカスタマイズできます：

```python
# baseline-gpt5.py または baseline-gpt5.1.py

# Prompt paths
SYSTEM_PROMPT_PATH = "prompts/system_prompt.md"
USER_PROMPT_TEMPLATE_PATH = "prompts/user_prompt_template.md"

# Web fetching settings
FETCH_WEB_CONTENT = True  # False にするとWeb取得を無効化
MAX_REFERENCE_LENGTH = 3000  # 参考文献あたりの最大文字数（0で無制限）
```

**重要**: `MAX_REFERENCE_LENGTH`のデフォルトは3000文字です。これは処理時間を短縮するための設定です。長い参考文献は途中で切り詰められます。必要に応じて調整してください。

## 使用方法

### 依存パッケージのインストール

WebFetch機能を使用する場合（Jina AI Reader経由）：

```bash
uv pip install requests
```

### スクリプトの実行

```bash
# GPT-5版
python src/single-prompt/baseline-gpt5.py

# GPT-5.1版（Responses API）
python src/single-prompt/baseline-gpt5.1.py
```

## トラブルシューティング

### プロンプトファイルが見つからない

エラーメッセージ：`FileNotFoundError: Prompt template not found`

**解決方法**: スクリプトを実行するディレクトリ（プロジェクトルート）を確認してください。
`prompts/`ディレクトリはプロジェクトルートからの相対パスで参照されます。

### WebFetch機能が利用できない

警告メッセージ：`⚠️ WebFetch機能にはrequestsが必要です`

**解決方法**:
```bash
uv pip install requests
```

**注意**: WebFetch機能はJina AI Readerを使用します。インターネット接続が必要です。

### prompt_builderモジュールが見つからない

警告メッセージ：`⚠️ prompt_builder module not found, using inline prompts`

**解決方法**: `prompt_builder.py`が`src/single-prompt/`ディレクトリに存在することを確認してください。
見つからない場合、スクリプトはフォールバックとしてインラインプロンプトを使用します。

## プロンプト評価のヒント

プロンプトの効果を評価する際は、以下の点に注目してください：

1. **数値の具体性**: 「適量」などの曖昧な表現が減っているか
2. **準備ステップの有無**: 機器の予熱などが含まれているか
3. **操作順序の論理性**: 時系列的に正しい順序か
4. **コントロールの設定**: 適切なコントロールが含まれているか
5. **根拠の明示**: 各操作の理由が説明されているか

## ライセンス

LA-Bench 2025プロジェクトに準拠
