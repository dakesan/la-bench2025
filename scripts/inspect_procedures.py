#!/usr/bin/env python3
"""
Inspect LA-Bench procedure JSONL file to identify entries with fewer than 10 procedure steps.
"""
import json
from pathlib import Path


def inspect_jsonl(file_path: Path):
    """Inspect JSONL file and report procedure step counts."""
    results = []

    with open(file_path, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            if not line.strip():
                continue

            try:
                entry = json.loads(line)
                entry_id = entry.get('id', f'line_{line_num}')

                # Handle both formats: "procedure" string and "output.procedure_steps" array
                if 'output' in entry and 'procedure_steps' in entry['output']:
                    # New format: array of step objects
                    step_count = len(entry['output']['procedure_steps'])
                elif 'procedure' in entry:
                    # Old format: string with "Step X:" lines
                    procedure = entry.get('procedure', '')
                    steps = [line for line in procedure.split('\n')
                            if line.strip().startswith('Step ')]
                    step_count = len(steps)
                else:
                    step_count = 0

                results.append({
                    'id': entry_id,
                    'step_count': step_count,
                    'needs_refinement': step_count < 10
                })

            except json.JSONDecodeError as e:
                print(f"⚠️  Line {line_num}: JSON decode error - {e}")
                continue

    # Report summary
    print("=" * 80)
    print("📊 Procedure Step Count Inspection Report")
    print("=" * 80)
    print(f"Total entries: {len(results)}\n")

    # Entries needing refinement
    needs_refinement = [r for r in results if r['needs_refinement']]
    print(f"❌ Entries with < 10 steps: {len(needs_refinement)}")
    print(f"✅ Entries with >= 10 steps: {len(results) - len(needs_refinement)}\n")

    if needs_refinement:
        print("Entries requiring refinement:")
        print("-" * 80)
        for r in needs_refinement:
            print(f"  • {r['id']}: {r['step_count']} steps")
        print()

    # Detailed statistics
    print("Detailed breakdown:")
    print("-" * 80)
    for r in sorted(results, key=lambda x: x['step_count']):
        status = "❌" if r['needs_refinement'] else "✅"
        print(f"  {status} {r['id']}: {r['step_count']} steps")

    return needs_refinement


if __name__ == "__main__":
    file_path = Path("/Users/oodakemac/Desktop/la-bench-agent-dev/outputs/runs/public_test_final_20251120.jsonl")

    if not file_path.exists():
        print(f"❌ File not found: {file_path}")
        exit(1)

    needs_refinement = inspect_jsonl(file_path)

    if needs_refinement:
        print("\n" + "=" * 80)
        print("🔧 Action Required")
        print("=" * 80)
        print("The following IDs need to be refined using procedure-refiner skill:")
        for r in needs_refinement:
            print(f"  - {r['id']}")
