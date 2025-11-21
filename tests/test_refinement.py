#!/usr/bin/env python3
"""Test refinement prompt generation"""

from dataclasses import dataclass
from typing import List


@dataclass
class Step:
    id: int
    text: str


@dataclass
class ExampleInput:
    instruction: str


@dataclass
class ExampleSample:
    id: str
    input: ExampleInput


MAX_STEPS = 50
MAX_SENTENCES_PER_STEP = 10


def build_refinement_prompt(
    sample: ExampleSample, previous_steps: List[Step], validation_errors: List[str]
) -> str:
    """
    Build refinement prompt using previous output and validation errors
    """
    lines = []

    # System context
    lines.append("あなたは生命科学実験の専門家です。")
    lines.append("以下の実験手順を検証したところ、いくつかのエラーが見つかりました。")
    lines.append("前回生成した手順を基に、エラーを修正した手順を生成してください。")
    lines.append("")

    # Original instruction
    lines.append(f"【元の実験指示】\n{sample.input.instruction}")
    lines.append("")

    # Previous output
    lines.append("【前回生成した手順】")
    for step in previous_steps:
        lines.append(f"{step.id}. {step.text}")
    lines.append("")

    # Validation errors
    lines.append("【検証エラー】")
    for error in validation_errors:
        lines.append(f"- {error}")
    lines.append("")

    # Instructions for refinement
    lines.append("【修正の指示】")
    lines.append("以下の制約を厳守して手順を修正してください：")
    lines.append(f"1. 手順数は最大{MAX_STEPS}ステップ")
    lines.append(f"2. 各ステップは{MAX_SENTENCES_PER_STEP}文以下で簡潔に記述")
    lines.append("3. ステップIDは1から昇順の連番")
    lines.append("")
    lines.append("【修正方法のヒント】")
    lines.append("- 文数が多いステップは、複数の文を1つにまとめるか、冗長な説明を削除してください")
    lines.append("- 同様の操作は統合し、重複を避けてください")
    lines.append("- 実験の本質的な情報（温度、時間、濃度など）は必ず保持してください")
    lines.append("- 必要に応じて、詳細な説明を簡潔な表現に置き換えてください")
    lines.append("")
    lines.append("修正した手順をJSON形式で出力してください。")

    return "\n".join(lines)


def main():
    print("=" * 60)
    print("Refinement Prompt Generation Test")
    print("=" * 60)

    # Sample data
    sample = ExampleSample(
        id="test_sample_1",
        input=ExampleInput(instruction="タンパク質の定量分析を行う実験手順を作成してください。Bradford法を使用し、BSAを標準物質として使用します。"),
    )

    # Previous steps with validation errors
    previous_steps = [
        Step(
            1,
            "まず、恒温槽を37°Cに設定します。次に、試薬を室温に戻します。その後、マイクロピペットの校正を確認します。"
            "さらに、実験台をエタノールで清掃します。最後に、必要な器具をすべて準備します。"
            "クリーンベンチをUV照射で滅菌します。氷浴を準備します。蒸留水を用意します。"
            "Bradford試薬を冷蔵庫から取り出します。BSA標準液を解凍します。サンプルを準備します。",
        ),
        Step(2, "BSA標準液を段階希釈して検量線用の標準液を調製します。濃度は0.1, 0.2, 0.5, 1.0, 2.0 mg/mLとします。"),
        Step(3, "各標準液100 μLとBradford試薬1 mLを混合し、室温で5分間インキュベートします。"),
    ]

    validation_errors = [
        "procedure_steps[1] の文数が多すぎます: 11文 (最大: 10文)",
    ]

    # Generate refinement prompt
    prompt = build_refinement_prompt(sample, previous_steps, validation_errors)

    print("\n【生成されたRefinementプロンプト】")
    print("-" * 60)
    print(prompt)
    print("-" * 60)

    print("\n✅ Refinementプロンプト生成成功")
    print("\nこのプロンプトは以下の情報を含んでいます：")
    print("1. 元の実験指示")
    print("2. 前回生成した手順（エラーを含む）")
    print("3. 検証エラーの詳細")
    print("4. 修正の具体的な指示とヒント")
    print("\nモデルはこのプロンプトを使用して、エラーを修正した手順を生成します。")


if __name__ == "__main__":
    main()
