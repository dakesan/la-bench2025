#!/usr/bin/env python3
"""
Inspect LA-Bench procedure JSONL file to identify steps with more than 10 sentences.
"""
import json
import re
from pathlib import Path
from typing import List, Dict, Any


def count_sentences(text: str) -> int:
    """
    Count the number of sentences in a text.
    Japanese sentences typically end with 。、!、?、:、;
    """
    # Remove leading/trailing whitespace
    text = text.strip()

    # Count sentence-ending punctuation marks
    # Japanese: 。 ! ? : ;
    # Also handle English periods, but be careful with decimals and abbreviations
    sentence_endings = re.findall(r'[。!?]|(?<!\d)\.(?!\d)', text)

    # If no sentence endings found but text exists, count as 1 sentence
    count = len(sentence_endings)
    if count == 0 and text:
        count = 1

    return count


def inspect_jsonl(file_path: Path):
    """Inspect JSONL file and report sentence counts per step."""
    all_violations = []
    summary = []

    with open(file_path, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            if not line.strip():
                continue

            try:
                entry = json.loads(line)
                entry_id = entry.get('id', f'line_{line_num}')

                # Handle both formats
                if 'output' in entry and 'procedure_steps' in entry['output']:
                    steps = entry['output']['procedure_steps']
                    violations = []

                    for step in steps:
                        step_id = step.get('id', '?')
                        step_text = step.get('text', '')
                        sentence_count = count_sentences(step_text)

                        if sentence_count > 10:
                            violations.append({
                                'step_id': step_id,
                                'sentence_count': sentence_count,
                                'text_preview': step_text[:100] + '...' if len(step_text) > 100 else step_text
                            })

                    summary.append({
                        'id': entry_id,
                        'total_steps': len(steps),
                        'violations': len(violations),
                        'max_sentences': max([count_sentences(s.get('text', '')) for s in steps]) if steps else 0
                    })

                    if violations:
                        all_violations.append({
                            'entry_id': entry_id,
                            'violations': violations
                        })

            except json.JSONDecodeError as e:
                print(f"⚠️  Line {line_num}: JSON decode error - {e}")
                continue

    # Report summary
    print("=" * 80)
    print("📊 Procedure Sentence Count Inspection Report")
    print("=" * 80)
    print(f"Total entries: {len(summary)}\n")

    # Entries with violations
    entries_with_violations = [s for s in summary if s['violations'] > 0]
    print(f"❌ Entries with steps > 10 sentences: {len(entries_with_violations)}")
    print(f"✅ Entries with all steps <= 10 sentences: {len(summary) - len(entries_with_violations)}\n")

    # Summary table
    print("Summary by entry:")
    print("-" * 80)
    print(f"{'Entry ID':<20} {'Total Steps':>12} {'Violations':>12} {'Max Sentences':>15}")
    print("-" * 80)

    for s in sorted(summary, key=lambda x: x['violations'], reverse=True):
        status = "❌" if s['violations'] > 0 else "✅"
        print(f"{status} {s['id']:<18} {s['total_steps']:>12} {s['violations']:>12} {s['max_sentences']:>15}")

    # Detailed violation report
    if all_violations:
        print("\n" + "=" * 80)
        print("📝 Detailed Violation Report")
        print("=" * 80)

        for entry in all_violations:
            print(f"\n🔴 {entry['entry_id']}")
            print("-" * 80)

            for v in entry['violations']:
                print(f"  Step {v['step_id']}: {v['sentence_count']} sentences")
                print(f"    Preview: {v['text_preview']}")
                print()

    return all_violations


if __name__ == "__main__":
    file_path = Path("/Users/oodakemac/Desktop/la-bench-agent-dev/outputs/runs/public_test_final_20251120.jsonl")

    if not file_path.exists():
        print(f"❌ File not found: {file_path}")
        exit(1)

    violations = inspect_jsonl(file_path)

    if violations:
        print("\n" + "=" * 80)
        print("🔧 Action Required")
        print("=" * 80)
        print("The following entries have steps exceeding 10 sentences:")
        for v in violations:
            print(f"  - {v['entry_id']}: {len(v['violations'])} step(s) need refinement")
