#!/usr/bin/env python3
"""
LA-Bench Procedure Output JSONL I/O

Read and write generated procedure outputs in JSONL format.
Supports reading by ID, updating procedures, and writing new entries.
"""

import json
import sys
from pathlib import Path
from typing import Optional, List, Dict


def read_procedure(jsonl_path: str, entry_id: str) -> Optional[dict]:
    """
    Read a procedure entry from output JSONL file by ID.

    Args:
        jsonl_path: Path to the output JSONL file
        entry_id: ID of the entry to extract

    Returns:
        Dictionary containing the procedure data, or None if not found
    """
    jsonl_file = Path(jsonl_path)

    if not jsonl_file.exists():
        print(f"Error: File not found: {jsonl_path}", file=sys.stderr)
        return None

    try:
        with open(jsonl_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # Parse JSONL entries
        entries = []
        for line in content.strip().split('\n'):
            line = line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
                entries.append(entry)
            except json.JSONDecodeError:
                # Try multi-line parsing
                break

        # If compact JSONL parsing failed, try parsing as multi-line JSON objects
        if not entries:
            json_objects = []
            depth = 0
            current_obj = []

            for char in content:
                current_obj.append(char)
                if char == '{':
                    depth += 1
                elif char == '}':
                    depth -= 1
                    if depth == 0:
                        obj_str = ''.join(current_obj)
                        try:
                            entry = json.loads(obj_str)
                            json_objects.append(entry)
                        except json.JSONDecodeError as e:
                            print(f"Warning: Failed to parse JSON object: {e}", file=sys.stderr)
                        current_obj = []

            entries = json_objects

        # Search for the entry with matching ID
        for entry in entries:
            if entry.get('id') == entry_id:
                return entry

        print(f"Error: Entry with ID '{entry_id}' not found in {jsonl_path}", file=sys.stderr)
        return None

    except Exception as e:
        print(f"Error reading file: {e}", file=sys.stderr)
        return None


def update_procedure(jsonl_path: str, entry_id: str, procedure_steps: List[Dict]) -> bool:
    """
    Update a procedure entry in the output JSONL file.

    Args:
        jsonl_path: Path to the output JSONL file
        entry_id: ID of the entry to update
        procedure_steps: New procedure steps list

    Returns:
        True if update successful, False otherwise
    """
    jsonl_file = Path(jsonl_path)

    if not jsonl_file.exists():
        print(f"Error: File not found: {jsonl_path}", file=sys.stderr)
        return False

    try:
        with open(jsonl_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # Parse all entries
        entries = []
        for line in content.strip().split('\n'):
            line = line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
                entries.append(entry)
            except json.JSONDecodeError:
                break

        # If compact JSONL parsing failed, try multi-line parsing
        if not entries:
            json_objects = []
            depth = 0
            current_obj = []

            for char in content:
                current_obj.append(char)
                if char == '{':
                    depth += 1
                elif char == '}':
                    depth -= 1
                    if depth == 0:
                        obj_str = ''.join(current_obj)
                        try:
                            entry = json.loads(obj_str)
                            json_objects.append(entry)
                        except json.JSONDecodeError as e:
                            print(f"Warning: Failed to parse JSON object: {e}", file=sys.stderr)
                        current_obj = []

            entries = json_objects

        # Update the entry
        updated = False
        for entry in entries:
            if entry.get('id') == entry_id:
                entry['output']['procedure_steps'] = procedure_steps
                updated = True
                break

        if not updated:
            print(f"Error: Entry with ID '{entry_id}' not found in {jsonl_path}", file=sys.stderr)
            return False

        # Write back to file (compact JSONL format)
        with open(jsonl_file, 'w', encoding='utf-8') as f:
            for entry in entries:
                f.write(json.dumps(entry, ensure_ascii=False) + '\n')

        return True

    except Exception as e:
        print(f"Error updating file: {e}", file=sys.stderr)
        return False


def write_procedure(jsonl_path: str, entry_id: str, procedure_steps: List[Dict]) -> bool:
    """
    Write a new procedure entry to the output JSONL file.
    If entry exists, updates it; otherwise appends new entry.

    Args:
        jsonl_path: Path to the output JSONL file
        entry_id: ID of the entry
        procedure_steps: Procedure steps list

    Returns:
        True if write successful, False otherwise
    """
    jsonl_file = Path(jsonl_path)

    # If file doesn't exist, create new
    if not jsonl_file.exists():
        jsonl_file.parent.mkdir(parents=True, exist_ok=True)
        entries = []
    else:
        try:
            with open(jsonl_file, 'r', encoding='utf-8') as f:
                content = f.read()

            # Parse all entries
            entries = []
            for line in content.strip().split('\n'):
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                    entries.append(entry)
                except json.JSONDecodeError:
                    break

            # If compact JSONL parsing failed, try multi-line parsing
            if not entries:
                json_objects = []
                depth = 0
                current_obj = []

                for char in content:
                    current_obj.append(char)
                    if char == '{':
                        depth += 1
                    elif char == '}':
                        depth -= 1
                        if depth == 0:
                            obj_str = ''.join(current_obj)
                            try:
                                entry = json.loads(obj_str)
                                json_objects.append(entry)
                            except json.JSONDecodeError as e:
                                print(f"Warning: Failed to parse JSON object: {e}", file=sys.stderr)
                            current_obj = []

                entries = json_objects

        except Exception as e:
            print(f"Error reading file: {e}", file=sys.stderr)
            return False

    # Check if entry exists and update, or append new
    updated = False
    for entry in entries:
        if entry.get('id') == entry_id:
            entry['output']['procedure_steps'] = procedure_steps
            updated = True
            break

    if not updated:
        # Append new entry
        new_entry = {
            "id": entry_id,
            "output": {
                "procedure_steps": procedure_steps
            }
        }
        entries.append(new_entry)

    try:
        # Write back to file (compact JSONL format)
        with open(jsonl_file, 'w', encoding='utf-8') as f:
            for entry in entries:
                f.write(json.dumps(entry, ensure_ascii=False) + '\n')

        return True

    except Exception as e:
        print(f"Error writing file: {e}", file=sys.stderr)
        return False


def main():
    """Main entry point for CLI usage."""
    if len(sys.argv) < 3:
        print("Usage:", file=sys.stderr)
        print("  Read:   procedure_io.py read <jsonl_path> <entry_id>", file=sys.stderr)
        print("  Update: procedure_io.py update <jsonl_path> <entry_id> <steps_json>", file=sys.stderr)
        print("  Write:  procedure_io.py write <jsonl_path> <entry_id> <steps_json>", file=sys.stderr)
        print("\nExample:", file=sys.stderr)
        print("  procedure_io.py read outputs/runs/generated.jsonl public_test_1", file=sys.stderr)
        sys.exit(1)

    command = sys.argv[1]

    if command == 'read':
        if len(sys.argv) != 4:
            print("Usage: procedure_io.py read <jsonl_path> <entry_id>", file=sys.stderr)
            sys.exit(1)

        jsonl_path = sys.argv[2]
        entry_id = sys.argv[3]

        result = read_procedure(jsonl_path, entry_id)

        if result:
            print(json.dumps(result, ensure_ascii=False, indent=2))
            sys.exit(0)
        else:
            sys.exit(1)

    elif command in ['update', 'write']:
        if len(sys.argv) != 5:
            print(f"Usage: procedure_io.py {command} <jsonl_path> <entry_id> <steps_json>", file=sys.stderr)
            sys.exit(1)

        jsonl_path = sys.argv[2]
        entry_id = sys.argv[3]
        steps_json = sys.argv[4]

        try:
            procedure_steps = json.loads(steps_json)
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON for procedure steps: {e}", file=sys.stderr)
            sys.exit(1)

        if command == 'update':
            success = update_procedure(jsonl_path, entry_id, procedure_steps)
        else:
            success = write_procedure(jsonl_path, entry_id, procedure_steps)

        if success:
            print(f"Successfully {command}d procedure for {entry_id}")
            sys.exit(0)
        else:
            sys.exit(1)

    else:
        print(f"Error: Unknown command '{command}'", file=sys.stderr)
        print("Valid commands: read, update, write", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
