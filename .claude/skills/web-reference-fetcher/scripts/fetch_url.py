#!/usr/bin/env python3
"""
Fetch web content from a URL using jina.ai reader API.

This script is a simple utility to fetch web content and convert it to markdown.
It is designed to be called by other tools/skills that need web content retrieval.
"""

import argparse
import subprocess
import sys
from pathlib import Path


def fetch_url_content(url: str, silent: bool = False) -> str:
    """
    Fetch URL content using jina.ai reader API via curl.

    Args:
        url: The URL to fetch
        silent: If True, suppress progress messages

    Returns:
        Markdown content from jina.ai

    Raises:
        subprocess.CalledProcessError: If curl fails
    """
    jina_url = f"https://r.jina.ai/{url}"

    if not silent:
        print(f"🔗 Fetching: {url}", file=sys.stderr)
        print(f"📡 Using jina.ai: {jina_url}", file=sys.stderr)

    # Use curl to fetch content
    result = subprocess.run(
        ['curl', '-s', jina_url],
        capture_output=True,
        text=True,
        check=True
    )

    if not silent:
        print(f"✅ Fetched {len(result.stdout)} characters", file=sys.stderr)

    return result.stdout


def save_content(content: str, output_path: Path, silent: bool = False) -> None:
    """
    Save content to a file.

    Args:
        content: Content to save
        output_path: Path where the file should be saved
        silent: If True, suppress progress messages
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(content)

    if not silent:
        print(f"💾 Saved to: {output_path}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(
        description='Fetch web content from a URL using jina.ai reader API'
    )
    parser.add_argument(
        'url',
        help='URL to fetch content from'
    )
    parser.add_argument(
        '--output',
        help='Optional output file path to save content'
    )
    parser.add_argument(
        '--silent',
        action='store_true',
        help='Suppress progress messages (stderr)'
    )

    args = parser.parse_args()

    try:
        # Fetch content
        content = fetch_url_content(args.url, silent=args.silent)

        # Save to file if output path is provided
        if args.output:
            save_content(content, Path(args.output), silent=args.silent)

        # Always print content to stdout for piping
        print(content)

    except subprocess.CalledProcessError as e:
        print(f"❌ Error fetching URL: {e}", file=sys.stderr)
        if e.stderr:
            print(f"   Details: {e.stderr}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
