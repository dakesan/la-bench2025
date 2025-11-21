# LA-Bench Agent Development - Project Structure

## ディレクトリ構造

```
la-bench-agent-dev/
├── .claude/
│   ├── agents/                      # Subagentベースのエージェント
│   │   ├── procedure-generator/
│   │   │   └── SKILL.md
│   │   ├── README_procedure_generator.md
│   │   └── web-reference-fetcher.md
│   │
│   └── skills/                      # スクリプトベーススキル
│       ├── la-bench-parser/
│       │   ├── SKILL.md
│       │   └── scripts/
│       │       └── parse_labench.py
│       │
│       ├── web-reference-fetcher/
│       │   ├── SKILL.md
│       │   └── scripts/
│       │       └── fetch_url.py
│       │
│       ├── procedure-checker/
│       │   ├── SKILL.md
│       │   └── scripts/
│       │       └── validate_procedure.py
│       │
│       └── la-bench-procedure-generator/
│           └── SKILL.md
│
├── workdir/                         # 作業ディレクトリ（標準化）
│   └── {filename}_{entry_id}/
│       ├── input.json
│       ├── references/
│       │   └── ref_*.md
│       ├── procedure.json
│       └── review.md
│
├── data/                            # LA-Benchデータセット
│   ├── public_test.jsonl
│   └── private_test_input.jsonl
│
├── DIRECTORY_STRUCTURE.md          # ディレクトリ構造の詳細
├── SKILL_REFACTORING.md            # スキルリファクタリングガイド
└── PROJECT_STRUCTURE.md            # このファイル
```

## コンポーネント分類

### 1. Agents (`.claude/agents/`)

**特徴:**
- Subagentを呼び出してロジックを実行
- オーケストレーション、ファイルI/O、検証に専念
- 複雑なロジックをsubagentに委譲

**例:**
- `procedure-generator`: 実験手順生成オーケストレーター

### 2. Skills (`.claude/skills/`)

**特徴:**
- スクリプトベースまたはシンプルな処理
- データ取得、解析、検証
- 独立した機能単位

**例:**
- `la-bench-parser`: JSONLファイルからデータ抽出
- `web-reference-fetcher`: URLからコンテンツ取得
- `procedure-checker`: 手順の形式・意味的検証

### 3. Workdir (`workdir/`)

**標準化されたディレクトリ構造:**

```
workdir/{filename}_{entry_id}/
├── input.json              # la-bench-parser出力
├── references/             # web-reference-fetcher出力
│   ├── ref_1.md
│   ├── ref_2.md
│   └── ref_N.md
├── procedure.json          # procedure-generator出力
└── review.md               # procedure-checker出力
```

**命名規則:**
- `{filename}`: JSONLファイル名（拡張子なし）
- `{entry_id}`: 実験エントリID
- 例: `public_test_public_test_1/`

## ワークフロー

### 標準的な実験手順生成ワークフロー

```
1. Parse Input
   la-bench-parser
   └→ workdir/{filename}_{entry_id}/input.json

2. Fetch References
   web-reference-fetcher
   └→ workdir/{filename}_{entry_id}/references/ref_*.md

3. Generate Procedure
   procedure-generator (agent)
   ├─ Read: input.json, references/*.md
   ├─ Invoke: Subagent
   └→ workdir/{filename}_{entry_id}/procedure.json

4. Review Procedure
   procedure-checker
   ├─ Read: input.json, procedure.json
   ├─ Validate: Formal & semantic
   └→ workdir/{filename}_{entry_id}/review.md
```

### コマンド例

```bash
# 1. Parse
mkdir -p workdir/public_test_public_test_1
python .claude/skills/la-bench-parser/scripts/parse_labench.py \
  data/public_test.jsonl public_test_1 \
  > workdir/public_test_public_test_1/input.json

# 2. Fetch References
mkdir -p workdir/public_test_public_test_1/references
python3 .claude/skills/web-reference-fetcher/scripts/fetch_url.py \
  "https://kikakurui.com/k6/K6251-2017-01.html" \
  --output workdir/public_test_public_test_1/references/ref_1.md

# 3. Generate (via agent)
# .claude/agents/procedure-generator を使用
Skill(skill="procedure-generator")  # agentとして動作

# 4. Review (via skill)
Skill(skill="procedure-checker")
```

## 設計原則

### 1. Single Responsibility
- 各コンポーネントは明確な1つの責任
- Agents: オーケストレーション
- Skills: 特定機能の実行
- Subagents: 複雑なロジック

### 2. Standardization
- ディレクトリ構造の統一
- ファイル命名規則の厳格化
- 入出力インターフェースの標準化

### 3. Separation of Concerns
- ロジック vs オーケストレーション
- データ vs メタデータ
- 一時ファイル vs 最終成果物

### 4. Reusability
- Subagentは複数のagentから利用可能
- Skillsは独立して再利用可能
- 標準化されたI/Oで組み合わせ自由

## 開発ガイド

### 新しいAgentの追加

1. `.claude/agents/`に新ディレクトリ作成
2. `SKILL.md`でオーケストレーションロジック定義
3. Subagentプロンプトを埋め込む
4. 標準ディレクトリ構造を使用

### 新しいSkillの追加

1. `.claude/skills/`に新ディレクトリ作成
2. `SKILL.md`で機能説明
3. `scripts/`にスクリプト配置
4. 標準ディレクトリ構造を使用

### ベストプラクティス

- **File I/O**: 常に標準パスを使用
- **Error Handling**: 適切なエラーハンドリング
- **Validation**: 出力を必ず検証
- **Documentation**: SKILL.mdを詳細に記述
- **Testing**: 各コンポーネントを単独でテスト可能に

## 参考資料

- [.claude/agents/README_procedure_generator.md](.claude/agents/README_procedure_generator.md) - procedure-generator詳細
- [DIRECTORY_STRUCTURE.md](DIRECTORY_STRUCTURE.md) - ディレクトリ構造詳細
- [SKILL_REFACTORING.md](SKILL_REFACTORING.md) - リファクタリングガイド
