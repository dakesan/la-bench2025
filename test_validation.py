#!/usr/bin/env python3
"""Test validation functions - standalone version"""

from dataclasses import dataclass
from typing import List


@dataclass
class Step:
    id: int
    text: str


# Copy of validation functions from baseline-gemini.py
MAX_STEPS = 50
MAX_SENTENCES_PER_STEP = 10


def count_sentences(text: str) -> int:
    """Count the number of sentences in text using Japanese sentence delimiters"""
    # Japanese sentence delimiters: 。！？
    # Also count . ! ? for English sentences
    sentence_delimiters = ["。", "！", "？", ".", "!", "?"]

    # Remove trailing delimiters
    text = text.strip()

    # Count sentences by splitting on delimiters
    count = 0
    for delimiter in sentence_delimiters:
        count += text.count(delimiter)

    # If no delimiters found but text exists, count as 1 sentence
    if count == 0 and text:
        count = 1

    return count


def validate_procedure_steps(steps: List[Step]) -> tuple[bool, List[str]]:
    """
    Validate procedure steps against constraints

    Returns:
        tuple[bool, List[str]]: (is_valid, error_messages)
    """
    errors = []

    # Check number of steps
    if len(steps) > MAX_STEPS:
        errors.append(f"手順数が多すぎます: {len(steps)}ステップ (最大: {MAX_STEPS})")

    # Check each step
    for step in steps:
        # Check sentence count
        sentence_count = count_sentences(step.text)
        if sentence_count > MAX_SENTENCES_PER_STEP:
            errors.append(
                f"procedure_steps[{step.id}] の文数が多すぎます: "
                f"{sentence_count}文 (最大: {MAX_SENTENCES_PER_STEP}文)"
            )

        # Check if text is empty
        if not step.text.strip():
            errors.append(f"procedure_steps[{step.id}] のテキストが空です")

    # Check step IDs are sequential starting from 1
    expected_ids = list(range(1, len(steps) + 1))
    actual_ids = [s.id for s in steps]
    if actual_ids != expected_ids:
        errors.append(f"ステップIDが1から昇順になっていません: {actual_ids}")

    is_valid = len(errors) == 0
    return is_valid, errors


def test_count_sentences():
    """Test sentence counting"""
    test_cases = [
        ("これはテストです。", 1),
        ("これはテストです。二つ目の文です。", 2),
        ("一つ目。二つ目。三つ目。", 3),
        ("疑問文ですか？", 1),
        ("感嘆文です！", 1),
        ("This is English. Second sentence.", 2),
        ("混在です。Mixed sentence.", 2),
        ("区切りなし", 1),
        ("複数の句点。。。", 3),
        ("", 0),
    ]

    print("=== count_sentences テスト ===")
    all_passed = True
    for text, expected in test_cases:
        result = count_sentences(text)
        status = "✅" if result == expected else "❌"
        if result != expected:
            all_passed = False
        print(f'{status} 「{text}」 → {result} (期待値: {expected})')

    return all_passed


def test_validate_procedure_steps():
    """Test procedure step validation"""
    print("\n=== validate_procedure_steps テスト ===")
    all_passed = True

    # Test 1: Valid steps
    valid_steps = [
        Step(1, "ステップ1です。"),
        Step(2, "ステップ2です。"),
        Step(3, "ステップ3です。"),
    ]
    is_valid, errors = validate_procedure_steps(valid_steps)
    if is_valid and len(errors) == 0:
        print("✅ テスト1: 正常なステップ - PASS")
    else:
        print(f"❌ テスト1: 正常なステップ - FAIL (errors: {errors})")
        all_passed = False

    # Test 2: Too many sentences
    long_step = Step(1, "文1。文2。文3。文4。文5。文6。文7。文8。文9。文10。文11。")
    is_valid, errors = validate_procedure_steps([long_step])
    if not is_valid and any("文数が多すぎます" in err for err in errors):
        print("✅ テスト2: 文数超過検出 - PASS")
        print(f"   エラー: {errors[0]}")
    else:
        print(f"❌ テスト2: 文数超過検出 - FAIL (errors: {errors})")
        all_passed = False

    # Test 3: Non-sequential IDs
    bad_ids = [Step(1, "A。"), Step(3, "B。"), Step(2, "C。")]
    is_valid, errors = validate_procedure_steps(bad_ids)
    if not is_valid and any("昇順になっていません" in err for err in errors):
        print("✅ テスト3: ID順序不正検出 - PASS")
        print(f"   エラー: {errors[0]}")
    else:
        print(f"❌ テスト3: ID順序不正検出 - FAIL (errors: {errors})")
        all_passed = False

    # Test 4: Empty text
    empty_step = Step(1, "")
    is_valid, errors = validate_procedure_steps([empty_step])
    if not is_valid and any("テキストが空です" in err for err in errors):
        print("✅ テスト4: 空テキスト検出 - PASS")
        print(f"   エラー: {errors[0]}")
    else:
        print(f"❌ テスト4: 空テキスト検出 - FAIL (errors: {errors})")
        all_passed = False

    # Test 5: Maximum steps (exactly 50)
    max_steps = [Step(i, f"ステップ{i}。") for i in range(1, 51)]
    is_valid, errors = validate_procedure_steps(max_steps)
    if is_valid and len(errors) == 0:
        print("✅ テスト5: 最大ステップ数(50) - PASS")
    else:
        print(f"❌ テスト5: 最大ステップ数(50) - FAIL (errors: {errors})")
        all_passed = False

    # Test 6: Too many steps (51)
    too_many_steps = [Step(i, f"ステップ{i}。") for i in range(1, 52)]
    is_valid, errors = validate_procedure_steps(too_many_steps)
    if not is_valid and any("手順数が多すぎます" in err for err in errors):
        print("✅ テスト6: ステップ数超過検出 - PASS")
        print(f"   エラー: {errors[0]}")
    else:
        print(f"❌ テスト6: ステップ数超過検出 - FAIL (errors: {errors})")
        all_passed = False

    # Test 7: Maximum sentences per step (exactly 10)
    max_sentences = "文1。文2。文3。文4。文5。文6。文7。文8。文9。文10。"
    max_sent_step = Step(1, max_sentences)
    is_valid, errors = validate_procedure_steps([max_sent_step])
    if is_valid and len(errors) == 0:
        print("✅ テスト7: 最大文数(10) - PASS")
    else:
        print(f"❌ テスト7: 最大文数(10) - FAIL (errors: {errors})")
        all_passed = False

    # Test 8: Multiple errors at once
    multi_error_steps = [
        Step(1, "文1。文2。文3。文4。文5。文6。文7。文8。文9。文10。文11。"),  # Too many sentences
        Step(3, ""),  # Empty and wrong ID
    ]
    is_valid, errors = validate_procedure_steps(multi_error_steps)
    if not is_valid and len(errors) >= 2:
        print("✅ テスト8: 複数エラー検出 - PASS")
        for err in errors:
            print(f"   - {err}")
    else:
        print(f"❌ テスト8: 複数エラー検出 - FAIL (errors: {errors})")
        all_passed = False

    return all_passed


def main():
    print("=" * 60)
    print("Validation Functions Test")
    print("=" * 60)

    test1_passed = test_count_sentences()
    test2_passed = test_validate_procedure_steps()

    print("\n" + "=" * 60)
    if test1_passed and test2_passed:
        print("✅ すべてのテスト成功")
        print("=" * 60)
        return 0
    else:
        print("❌ 一部のテスト失敗")
        print("=" * 60)
        return 1


if __name__ == "__main__":
    exit(main())
