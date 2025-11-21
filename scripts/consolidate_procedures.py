#!/usr/bin/env python3
"""
Consolidate all procedure.json files from workdir into a single JSONL file.
"""

import json
from pathlib import Path
from typing import Dict, Any
import re


def extract_test_id(dirname: str) -> str:
    """Extract test ID from directory name like 'public_test_public_test_1' -> 'public_test_1'"""
    match = re.search(r'public_test_(\d+)', dirname)
    if match:
        return f"public_test_{match.group(1)}"
    return dirname


def load_procedure(procedure_path: Path) -> Dict[str, Any]:
    """Load procedure JSON file and return its content in the expected format"""
    with open(procedure_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # If data is already a list (procedure_steps), wrap it
    if isinstance(data, list):
        return {"procedure_steps": data}
    # If it's already in the correct format, return as is
    elif isinstance(data, dict) and "procedure_steps" in data:
        return data
    else:
        raise ValueError(f"Unexpected data format in {procedure_path}")


def main():
    workdir = Path('/Users/oodakemac/Desktop/la-bench-agent-dev/workdir')
    output_file = Path('/Users/oodakemac/Desktop/la-bench-agent-dev/outputs/runs/public_test_final_20251120.jsonl')

    # Find all public_test_public_test_* directories
    test_dirs = sorted([d for d in workdir.iterdir() if d.is_dir() and d.name.startswith('public_test_public_test_')])

    results = []

    for test_dir in test_dirs:
        procedure_file = test_dir / 'procedure.json'

        if not procedure_file.exists():
            print(f"Warning: {procedure_file} does not exist, skipping...")
            continue

        try:
            # Load procedure
            procedure_data = load_procedure(procedure_file)

            # Extract test ID from directory name
            test_id = extract_test_id(test_dir.name)

            # Create output format matching the reference
            output_entry = {
                "id": test_id,
                "output": procedure_data
            }

            results.append(output_entry)
            print(f"✓ Loaded {test_id} from {test_dir.name}")

        except Exception as e:
            print(f"Error processing {test_dir}: {e}")
            continue

    # Sort by test ID number
    results.sort(key=lambda x: int(re.search(r'(\d+)$', x['id']).group(1)))

    # Write to JSONL file
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, 'w', encoding='utf-8') as f:
        for entry in results:
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')

    print(f"\n✓ Successfully consolidated {len(results)} procedures")
    print(f"✓ Output written to: {output_file}")

    # Print summary
    print("\nIncluded test IDs:")
    for entry in results:
        num_steps = len(entry['output'].get('procedure_steps', []))
        print(f"  - {entry['id']}: {num_steps} steps")


if __name__ == '__main__':
    main()
