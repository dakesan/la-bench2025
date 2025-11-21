# LA-Bench Agent Directory Structure

## 標準化されたディレクトリ構造

全てのスキルは以下の統一されたディレクトリ構造を使用します:

```
workdir/
└── {filename}_{experiment_id}/
    ├── input.json                # la-bench-parser output
    ├── references/               # web-reference-fetcher outputs
    │   ├── ref_1.md
    │   ├── ref_2.md
    │   └── ref_N.md
    ├── procedure.json            # procedure-generator output
    ├── procedure_wrapped.json    # procedure-checker用ラップ版（一時ファイル）
    └── review.md                 # procedure-checker output
```

## ディレクトリ命名規則

### パターン: `{filename}_{experiment_id}`

**構成要素:**
- `{filename}`: JSONLファイル名（拡張子なし）
- `{experiment_id}`: 実験エントリID

**例:**

| JSONLファイル | Entry ID | ディレクトリ名 |
|--------------|----------|---------------|
| `data/public_test.jsonl` | `public_test_1` | `workdir/public_test_public_test_1/` |
| `data/private_test_input.jsonl` | `private_test_5` | `workdir/private_test_input_private_test_5/` |
| `data/validation.jsonl` | `exp_042` | `workdir/validation_exp_042/` |

## ファイル命名規則

### 1. input.json
- **生成元**: la-bench-parser
- **内容**: パースされた実験データ（instruction, mandatory_objects, source_protocol_steps, expected_final_states, references）
- **形式**: JSON
- **固定名**: 常に `input.json`

### 2. references/ref_N.md
- **生成元**: web-reference-fetcher
- **内容**: 取得したreferenceのマークダウンコンテンツ
- **形式**: Markdown
- **命名**: `ref_1.md`, `ref_2.md`, `ref_3.md`, ...（元のreference IDに対応）

### 3. procedure.json
- **生成元**: procedure-generator
- **内容**: 生成された実験手順（ステップ配列）
- **形式**: JSON配列 `[{"id": 1, "text": "..."},...]`
- **固定名**: 常に `procedure.json`

### 4. procedure_wrapped.json
- **生成元**: procedure-checker（検証用の一時ファイル）
- **内容**: `{"procedure_steps": [...]}`形式でラップされた手順
- **形式**: JSON
- **固定名**: 常に `procedure_wrapped.json`
- **用途**: validate_procedure.pyスクリプト用

### 5. review.md
- **生成元**: procedure-checker
- **内容**: 詳細な品質レビューレポート
- **形式**: Markdown
- **固定名**: 常に `review.md`

## スキルごとの入出力仕様

### la-bench-parser

**入力:**
- JSONLファイルパス: `data/public_test.jsonl`
- Entry ID: `public_test_1`

**処理:**
```bash
mkdir -p workdir/public_test_public_test_1
python .claude/skills/la-bench-parser/scripts/parse_labench.py \
  data/public_test.jsonl public_test_1 \
  > workdir/public_test_public_test_1/input.json
```

**出力:**
- `workdir/public_test_public_test_1/input.json`

---

### web-reference-fetcher

**入力:**
- JSONLファイル名: `public_test`
- Entry ID: `public_test_1`
- Reference URLs（input.jsonから抽出）

**処理:**
```bash
mkdir -p workdir/public_test_public_test_1/references

# Reference 1
python3 .claude/skills/web-reference-fetcher/scripts/fetch_url.py \
  "https://example.com/ref1" \
  --output workdir/public_test_public_test_1/references/ref_1.md

# Reference 2
python3 .claude/skills/web-reference-fetcher/scripts/fetch_url.py \
  "https://example.com/ref2" \
  --output workdir/public_test_public_test_1/references/ref_2.md
```

**出力:**
- `workdir/public_test_public_test_1/references/ref_1.md`
- `workdir/public_test_public_test_1/references/ref_2.md`
- ... (N個のreferenceに対応)

---

### procedure-generator

**入力:**
- `workdir/public_test_public_test_1/input.json`
- `workdir/public_test_public_test_1/references/ref_*.md`（オプション）

**処理:**
1. input.jsonを読み込み
2. reference filesを読み込み（存在する場合）
3. 実験手順を生成
4. JSONファイルに保存

**出力:**
- `workdir/public_test_public_test_1/procedure.json`

---

### procedure-checker

**入力:**
- `workdir/public_test_public_test_1/input.json`
- `workdir/public_test_public_test_1/procedure.json`

**処理:**
```bash
# 1. Wrap procedure for validation
python3 -c "
import json
with open('workdir/public_test_public_test_1/procedure.json', 'r') as f:
    steps = json.load(f)
wrapped = {'procedure_steps': steps}
with open('workdir/public_test_public_test_1/procedure_wrapped.json', 'w') as f:
    json.dump(wrapped, f, ensure_ascii=False, indent=2)
"

# 2. Run formal validation
python .claude/skills/procedure-checker/scripts/validate_procedure.py \
  workdir/public_test_public_test_1/procedure_wrapped.json

# 3. Generate comprehensive review
# (詳細な意味的評価とレポート生成)
```

**出力:**
- `workdir/public_test_public_test_1/procedure_wrapped.json`（一時ファイル）
- `workdir/public_test_public_test_1/review.md`

---

## フルワークフロー例

```bash
# 実験: data/public_test.jsonl の public_test_1

# Step 1: Parse input
mkdir -p workdir/public_test_public_test_1
python .claude/skills/la-bench-parser/scripts/parse_labench.py \
  data/public_test.jsonl public_test_1 \
  > workdir/public_test_public_test_1/input.json

# Step 2: Fetch references
mkdir -p workdir/public_test_public_test_1/references
python3 .claude/skills/web-reference-fetcher/scripts/fetch_url.py \
  "https://kikakurui.com/k6/K6251-2017-01.html" \
  --output workdir/public_test_public_test_1/references/ref_1.md
python3 .claude/skills/web-reference-fetcher/scripts/fetch_url.py \
  "https://webdesk.jsa.or.jp/preview/pre_jis_k_06250_000_000_2019_j_ed10_ch.pdf" \
  --output workdir/public_test_public_test_1/references/ref_2.md

# Step 3: Generate procedure
# (procedure-generatorスキルを使用)
# Output: workdir/public_test_public_test_1/procedure.json

# Step 4: Review procedure
python3 -c "
import json
with open('workdir/public_test_public_test_1/procedure.json', 'r') as f:
    steps = json.load(f)
wrapped = {'procedure_steps': steps}
with open('workdir/public_test_public_test_1/procedure_wrapped.json', 'w') as f:
    json.dump(wrapped, f, ensure_ascii=False, indent=2)
"
python .claude/skills/procedure-checker/scripts/validate_procedure.py \
  workdir/public_test_public_test_1/procedure_wrapped.json
# (procedure-checkerスキルでreview.md生成)
```

---

## ディレクトリクリーンアップ

実験完了後、不要な一時ファイルを削除:

```bash
# 一時ファイル削除
rm workdir/public_test_public_test_1/procedure_wrapped.json

# ディレクトリ全体削除（必要に応じて）
rm -rf workdir/public_test_public_test_1/
```

---

## マイグレーションガイド

既存の不統一な出力を新しい構造に移行:

```bash
# 例: public_test_1の場合
OLD_DIR="workdir"
NEW_DIR="workdir/public_test_public_test_1"

mkdir -p $NEW_DIR/references

# 移動
mv $OLD_DIR/tmp/public_test_1_parsed.json $NEW_DIR/input.json
mv $OLD_DIR/tmp/reference_1_raw.md $NEW_DIR/references/ref_1.md
mv $OLD_DIR/tmp/reference_2_raw.md $NEW_DIR/references/ref_2.md
mv $OLD_DIR/procedure-generator/public_test_1.json $NEW_DIR/procedure.json
mv $OLD_DIR/output/public_test_1_review.md $NEW_DIR/review.md

# 古いディレクトリ削除
rm -rf $OLD_DIR/tmp $OLD_DIR/procedure-generator $OLD_DIR/output $OLD_DIR/references
```

---

## ベストプラクティス

1. **ディレクトリ名の抽出**: ファイル名から拡張子を除去する際は、最後の`.`のみを除去
   ```python
   from pathlib import Path
   filename = Path("data/public_test.jsonl").stem  # "public_test"
   experiment_id = "public_test_1"
   dir_name = f"{filename}_{experiment_id}"  # "public_test_public_test_1"
   ```

2. **ディレクトリ作成**: 必ず`mkdir -p`で存在確認付きで作成
   ```bash
   mkdir -p workdir/{filename}_{experiment_id}/references
   ```

3. **ファイル存在確認**: 処理前にファイルの存在を確認
   ```python
   from pathlib import Path
   input_file = Path(f"workdir/{dir_name}/input.json")
   if not input_file.exists():
       raise FileNotFoundError(f"Input file not found: {input_file}")
   ```

4. **相対パス使用**: workdirからの相対パスを基準とする
   ```python
   base_dir = Path("workdir") / f"{filename}_{experiment_id}"
   input_path = base_dir / "input.json"
   procedure_path = base_dir / "procedure.json"
   ```
