#!/usr/bin/env python3
"""
Quick test for prompt_builder module
"""

import sys
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent / "src" / "single-prompt"))

try:
    from prompt_builder import (
        build_system_prompt,
        build_user_prompt,
        Step,
        ReferenceEntry,
        extract_url_from_reference
    )
    print("✅ prompt_builder module imported successfully")
except ImportError as e:
    print(f"❌ Import failed: {e}")
    sys.exit(1)

# Test 1: Load system prompt
print("\n" + "=" * 60)
print("Test 1: Loading system prompt")
print("=" * 60)
try:
    sys_prompt = build_system_prompt("prompts/system_prompt.md")
    print(f"✅ System prompt loaded ({len(sys_prompt)} characters)")
    print(f"First 200 chars: {sys_prompt[:200]}...")
except Exception as e:
    print(f"❌ Failed: {e}")

# Test 2: Build user prompt
print("\n" + "=" * 60)
print("Test 2: Building user prompt")
print("=" * 60)
try:
    steps = [
        Step(id=1, text="ステップ1の説明"),
        Step(id=2, text="ステップ2の説明")
    ]
    refs = [
        ReferenceEntry(id=1, text="参考文献1 https://example.com/paper1")
    ]

    user_prompt = build_user_prompt(
        instruction="テスト実験の指示",
        mandatory_objects={"試薬A", "機器B"},
        source_protocol_steps=steps,
        expected_final_states={"結果1", "結果2"},
        references=refs,
        template_path="prompts/user_prompt_template.md",
        fetch_web_content=False  # Disable web fetch for quick test
    )
    print(f"✅ User prompt built ({len(user_prompt)} characters)")
    print(f"First 500 chars:\n{user_prompt[:500]}...")
except Exception as e:
    print(f"❌ Failed: {e}")

# Test 3: URL extraction
print("\n" + "=" * 60)
print("Test 3: URL extraction from reference")
print("=" * 60)
test_cases = [
    "JIS K 6251:2017 https://kikakurui.com/k6/K6251-2017-01.html",
    "Paper title http://example.com/paper",
    "No URL in this text",
]
for case in test_cases:
    url = extract_url_from_reference(case)
    print(f"Input: {case[:50]}...")
    print(f"URL: {url}")
    print()

print("=" * 60)
print("✅ All tests completed")
print("=" * 60)
