# Skill Refactoring: procedure-generator

## 変更概要

procedure-generatorスキルを**オーケストレーション専用**に変更し、実際の手順生成ロジックを**subagent**に移植しました。

## Before (変更前)

```
procedure-generator skill (プロンプトベース)
├── 詳細な要件定義（SKILL.md内に記述）
├── 手順生成ロジック（スキル内で実行）
└── ファイル保存
```

**問題点:**
- スキルプロンプトが非常に長大（8KB以上）
- 要件とロジックが混在
- 再利用性が低い
- 他のワークフローから利用しにくい

## After (変更後)

```
procedure-generator skill (オーケストレーション)
├── ファイル読み込み
├── subagent呼び出し ← 実際の生成ロジック
│   └── 詳細な要件を含むプロンプト
└── 結果の保存と検証
```

**改善点:**
- スキルは入出力管理に専念（シンプル化）
- 生成ロジックはsubagentに委譲（分離）
- 要件定義はsubagentプロンプトに埋め込み（一元化）
- 他のスキルやワークフローから同じsubagent呼び出し可能（再利用性向上）

## 新しいワークフロー

### Step 1: 入力データ読み込み
```bash
workdir/{filename}_{entry_id}/input.json
```

### Step 2: Reference読み込み（オプション）
```bash
workdir/{filename}_{entry_id}/references/ref_*.md
```

### Step 3: Subagent呼び出し

**Task tool使用:**
```python
Task(
    subagent_type="general-purpose",
    prompt=f"""
    以下のLA-Bench形式の実験データから、詳細な実験手順を生成してください。

    ## 入力データ
    {input_data}

    ## Reference Materials
    {references}

    ## 出力要件
    JSON配列形式で出力:
    [
      {{"id": 1, "text": "..."}},
      ...
    ]

    ## 制約条件
    - 最大50ステップ
    - 各ステップ最大10文

    ## コア要件
    1. 数値の明示化
    2. 完全な実験デザイン
    3. 論理的な時系列構成
    4. 再現性の担保
    5. 安全性への配慮

    (詳細な要件はSKILL.md参照)
    """
)
```

### Step 4: 結果保存
```bash
workdir/{filename}_{entry_id}/procedure.json
```

### Step 5: 検証
- ステップ数 ≤ 50
- 各ステップ ≤ 10文
- 有効なJSON形式

### Step 6: 完了報告

## Subagentプロンプトの構造

```
1. 入力データセクション
   - Instruction
   - Mandatory Objects
   - Source Protocol Steps
   - Expected Final States
   - References

2. Reference Materials
   - 取得済みのref_*.mdコンテンツ

3. 出力要件
   - JSON配列形式
   - ステップ構造

4. 制約条件
   - 50ステップ制限
   - 10文制限
   - ID連番

5. コア要件（詳細）
   - 数値の明示化
   - 実験デザイン
   - 時系列構成
   - 再現性
   - 安全性

6. 推奨構造
   - 実験前準備
   - 試薬調製
   - サンプル処理
   - 培養/反応
   - 測定/検出
   - 後処理
```

## 利点

### 1. モジュール性の向上
- スキル = オーケストレーション
- Subagent = ロジック実行
- 明確な責任分離

### 2. 再利用性
他のスキルやワークフローから同じsubagentを呼び出し可能:

```python
# 別のスキルから同じsubagentを利用
Task(
    subagent_type="general-purpose",
    prompt="<同じ構造のプロンプト>"
)
```

### 3. テスト容易性
- Subagentの出力を単独でテスト可能
- スキルのオーケストレーション部分を単独でテスト可能

### 4. メンテナンス性
- 要件変更 → subagentプロンプトのみ修正
- ワークフロー変更 → スキルのみ修正
- 独立して改善可能

### 5. 拡張性
将来的に異なるsubagent typeを使用可能:

```python
# 例: 専用のprocedure-generation subagent
Task(
    subagent_type="procedure-generation",  # 専用subagent
    prompt="..."
)
```

## ファイル構造

### SKILL.md構成（簡潔化）

```markdown
# Procedure Generator

## Overview
オーケストレーション機能の説明

## Input Format
入力データ構造

## Output Format
出力先と形式

## Core Requirements Summary
要件の概要（詳細はsubagentプロンプト参照）

## Usage Workflow
Step 1-6の詳細手順
├── Step 3にsubagentプロンプトの完全版を記載
└── 実行例

## Important Context
学術研究目的の明記
```

## 移行ガイド

### 既存コードの移行

**Before:**
```python
# スキルプロンプトで直接生成
Skill(skill="procedure-generator")
```

**After:**
```python
# スキルがsubagentを呼び出す
Skill(skill="procedure-generator")
# (内部でTaskツールを使用)
```

**互換性:** スキルの呼び出し方は変わらないため、既存のワークフローは変更不要

### 新しい使用方法

直接subagentを呼び出すことも可能:

```python
# procedure-generatorスキルを経由せず直接呼び出し
input_data = read_json("workdir/public_test_public_test_1/input.json")
references = read_files("workdir/public_test_public_test_1/references/*.md")

result = Task(
    subagent_type="general-purpose",
    description="Generate experimental procedure",
    prompt=f"""
    以下のLA-Bench形式の実験データから...
    {input_data}
    {references}
    ...
    """
)

# 結果を保存
write_json("workdir/public_test_public_test_1/procedure.json", result)
```

## 今後の改善案

### 1. 専用subagent typeの作成
```python
# feature-dev:procedure-generator などの専用subagent
Task(subagent_type="feature-dev:procedure-generator", ...)
```

### 2. キャッシュ機能
同じ入力に対して再生成を避ける

### 3. バージョン管理
生成した手順にバージョンを付与

### 4. A/Bテスト
異なるsubagentやプロンプトで複数生成して比較

## まとめ

procedure-generatorスキルをオーケストレーション専用に変更し、実際の生成ロジックをsubagentに移植することで:

✅ スキルがシンプルになり保守しやすくなった
✅ 生成ロジックが再利用可能になった
✅ テストとデバッグが容易になった
✅ 将来的な拡張が容易になった
✅ 既存のワークフローとの互換性を維持

この設計パターンは他のスキル（procedure-checker等）にも適用可能です。
