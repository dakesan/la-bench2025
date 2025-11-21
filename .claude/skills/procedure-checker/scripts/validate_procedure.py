#!/usr/bin/env python3
"""
Validates generated procedure JSON against LA-Bench formal constraints.

This script checks:
1. Number of steps <= 50
2. Each step has <= 10 sentences
"""

import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple


def count_sentences(text: str) -> int:
    """
    Count the number of sentences in a text.

    Uses basic sentence boundary detection based on period, exclamation mark,
    and question mark followed by space or end of string.
    """
    # Remove extra whitespace
    text = text.strip()

    # Split by sentence-ending punctuation followed by space or end
    # This is a simple heuristic and may not be perfect for all cases
    sentences = re.split(r'[。.!?]\s+|[。.!?]$', text)

    # Filter out empty strings
    sentences = [s for s in sentences if s.strip()]

    return len(sentences)


def validate_procedure(procedure_data: Dict) -> Tuple[bool, List[str]]:
    """
    Validate a procedure JSON against formal constraints.

    Args:
        procedure_data: Dictionary containing the procedure data

    Returns:
        Tuple of (is_valid, list_of_errors)
    """
    errors = []

    # Check if procedure_steps exists
    if "procedure_steps" not in procedure_data:
        errors.append("Missing 'procedure_steps' field in JSON")
        return False, errors

    steps = procedure_data["procedure_steps"]

    # Constraint 1: Number of steps <= 50
    num_steps = len(steps)
    if num_steps > 50:
        errors.append(f"Too many steps: {num_steps} (maximum: 50)")

    # Constraint 2: Each step has <= 10 sentences
    for i, step in enumerate(steps, 1):
        if "text" not in step:
            errors.append(f"Step {i}: Missing 'text' field")
            continue

        sentence_count = count_sentences(step["text"])
        if sentence_count > 10:
            errors.append(
                f"Step {i}: Too many sentences ({sentence_count}, maximum: 10)\n"
                f"  Text: {step['text'][:100]}..."
            )

    is_valid = len(errors) == 0
    return is_valid, errors


def main():
    """Main entry point for the validation script."""
    if len(sys.argv) < 2:
        print("Usage: python validate_procedure.py <path_to_procedure_json>")
        sys.exit(1)

    json_path = Path(sys.argv[1])

    if not json_path.exists():
        print(f"Error: File not found: {json_path}")
        sys.exit(1)

    try:
        with open(json_path, "r", encoding="utf-8") as f:
            procedure_data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON file: {e}")
        sys.exit(1)

    is_valid, errors = validate_procedure(procedure_data)

    if is_valid:
        num_steps = len(procedure_data.get("procedure_steps", []))
        print(f"✅ Validation passed!")
        print(f"   Total steps: {num_steps}")
        sys.exit(0)
    else:
        print(f"❌ Validation failed with {len(errors)} error(s):")
        for error in errors:
            print(f"   - {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
