# Reference Fetch Test Tool

参考文献URLからコンテンツを取得してファイルに保存するテストツール

## 機能

- 単一URLのテスト
- JSONLファイルから全参考文献を自動抽出・取得
- 取得したコンテンツをMarkdownファイルとして保存
- 取得結果のサマリーをJSON形式で保存
- Jina AI Reader使用による高品質なMarkdown変換

## 使用方法

### 1. 単一URLのテスト

```bash
python3 test_reference_fetch.py --url "https://example.com/paper.html"
```

### 2. JSONLファイルから参考文献を取得（最初の1サンプルのみ）

```bash
python3 test_reference_fetch.py --limit 1
```

### 3. JSONLファイルから参考文献を取得（最初の3サンプル）

```bash
python3 test_reference_fetch.py --limit 3
```

### 4. 全サンプルの参考文献を取得

```bash
python3 test_reference_fetch.py
```

### 5. カスタムJSONLファイルの使用

```bash
python3 test_reference_fetch.py --jsonl data/example.jsonl --limit 5
```

### 6. 出力ディレクトリの指定

```bash
python3 test_reference_fetch.py --output-dir my_references --limit 1
```

### 7. 文字数制限の変更

```bash
# 2000文字に制限（デフォルトは3000文字）
python3 test_reference_fetch.py --limit 1 --max-length 2000

# 制限なし（非推奨：時間がかかります）
python3 test_reference_fetch.py --limit 1 --max-length 0
```

## オプション

| オプション | 説明 | デフォルト値 |
|----------|------|------------|
| `--url` | テストする単一URL | なし |
| `--jsonl` | 処理するJSONLファイル | `data/public_test.jsonl` |
| `--limit` | 処理するサンプル数の上限 | なし（全件） |
| `--output-dir` | 出力ディレクトリ | `outputs/reference_fetch` |
| `--max-length` | 参考文献あたりの最大文字数 | `3000` (0で無制限) |

## 出力ファイル

### ディレクトリ構造

```
outputs/reference_fetch/
└── 20251119_144712/              # タイムスタンプ付きディレクトリ
    ├── fetch_summary.json        # 取得結果サマリー
    ├── ref_public_test_1_ref1.md # 取得した参考文献1
    └── ref_public_test_1_ref2.md # 取得した参考文献2
```

### 参考文献ファイル形式

各参考文献は以下の形式で保存されます：

```markdown
# Reference Content

**URL**: https://kikakurui.com/k6/K6251-2017-01.html

**Fetched**: 2025-11-19 14:47:16

---

[Jina AI Readerで取得したMarkdownコンテンツ]
```

### サマリーファイル形式

`fetch_summary.json`には以下の情報が記録されます：

```json
[
  {
    "sample_id": "public_test_1",
    "ref_id": 1,
    "ref_text": "JIS K 6251:2017（加硫ゴム及び熱可塑性ゴム－引張特性の求め方） https://...",
    "url": "https://kikakurui.com/k6/K6251-2017-01.html",
    "content_length": 8016,
    "filepath": "outputs/reference_fetch/20251119_144712/ref_public_test_1_ref1.md",
    "success": true
  }
]
```

## 実行例

### 例1: 最初の1サンプルのテスト

```bash
$ python3 test_reference_fetch.py --limit 1

============================================================
Reference Content Fetch Test
Output directory: outputs/reference_fetch/20251119_144712
============================================================

============================================================
Testing references from: data/public_test.jsonl
============================================================
✅ Loaded 10 samples
📊 Processing first 1 samples only

📚 Found 2 references with URLs

[1/2] Sample: public_test_1, Ref: 1
URL: https://kikakurui.com/k6/K6251-2017-01.html
✅ Fetched 8016 chars → ref_public_test_1_ref1.md

[2/2] Sample: public_test_1, Ref: 2
URL: https://webdesk.jsa.or.jp/preview/pre_jis_k_06250_000_000_2019_j_ed10_ch.pdf
✅ Fetched 7891 chars → ref_public_test_1_ref2.md

============================================================
📊 Summary:
  Total references: 2
  Successful: 2
  Failed: 0
  Summary saved to: outputs/reference_fetch/20251119_144712/fetch_summary.json
============================================================
```

### 例2: 単一URLのテスト

```bash
$ python3 test_reference_fetch.py --url "https://kikakurui.com/k6/K6251-2017-01.html"

============================================================
Testing URL: https://kikakurui.com/k6/K6251-2017-01.html
============================================================
🌐 Fetching content...
📄 Content length: 8016 characters
First 500 chars:
Title: JISK6251:2017 加硫ゴム及び熱可塑性ゴム－引張特性の求め方

URL Source: https://kikakurui.com/k6/K6251-2017-01.html
...
💾 Saved to: outputs/reference_fetch/20251119_144800/ref_kikakurui.com_k6_K6251-2017-01.html.md
```

## 依存パッケージ

```bash
uv pip install requests
```

## トラブルシューティング

### エラー: `ModuleNotFoundError: No module named 'requests'`

**解決方法:**
```bash
uv pip install requests
```

### エラー: `FileNotFoundError: JSONL not found`

**解決方法:**
- JSONLファイルのパスを確認してください
- `--jsonl`オプションで正しいパスを指定してください

### タイムアウトエラー

一部のURLは取得に時間がかかる場合があります。デフォルトのタイムアウトは30秒です。

### PDFファイルの取得

Jina AI ReaderはPDFファイルもMarkdownに変換できます。PDFのURLも問題なく処理されます。

## 技術仕様

- **Webフェッチ**: Jina AI Reader (https://r.jina.ai/)
- **タイムアウト**: 30秒
- **最大コンテンツ長**: 8,000文字（超過分は切り詰め）
- **エンコーディング**: UTF-8

## 活用方法

### 1. プロンプト品質の確認

参考文献の内容を確認することで、プロンプトに含まれる情報の品質をチェックできます。

### 2. コンテンツ長の確認

各参考文献のコンテンツ長を確認し、トークン数を見積もることができます。

### 3. 取得失敗のデバッグ

`fetch_summary.json`で取得失敗したURLを特定し、問題を調査できます。

### 4. プロンプト設計の参考

実際に取得されるコンテンツを見ることで、より効果的なプロンプト設計が可能になります。

## 関連ファイル

- [src/single-prompt/prompt_builder.py](src/single-prompt/prompt_builder.py) - プロンプトビルダーモジュール
- [prompts/README.md](prompts/README.md) - プロンプトシステムの使用方法
- [PROMPT_ENHANCEMENTS.md](PROMPT_ENHANCEMENTS.md) - プロンプト改善の詳細
