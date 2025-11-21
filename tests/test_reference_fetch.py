#!/usr/bin/env python3
"""
Test script for fetching and saving reference content from URLs
"""

import sys
import json
from pathlib import Path
from datetime import datetime

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent / "src" / "single-prompt"))

try:
    from prompt_builder import (
        fetch_reference_content,
        extract_url_from_reference,
        parse_sample,
        load_example_jsonl
    )
    print("✅ prompt_builder module imported successfully")
except ImportError as e:
    print(f"❌ Import failed: {e}")
    sys.exit(1)


def save_reference_content(url: str, content: str, output_dir: Path, ref_id: str = None):
    """Save fetched reference content to file"""
    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)

    # Generate filename from URL or use ref_id
    if ref_id:
        filename = f"ref_{ref_id}.md"
    else:
        # Extract domain and path for filename
        clean_url = url.replace("https://", "").replace("http://", "")
        clean_url = clean_url.replace("/", "_").replace(":", "_")
        # Limit length
        if len(clean_url) > 100:
            clean_url = clean_url[:100]
        filename = f"ref_{clean_url}.md"

    filepath = output_dir / filename

    # Save content
    with filepath.open("w", encoding="utf-8") as f:
        f.write(f"# Reference Content\n\n")
        f.write(f"**URL**: {url}\n\n")
        f.write(f"**Fetched**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write("---\n\n")
        f.write(content)

    return filepath


def test_single_url(url: str, output_dir: Path, max_length: int = 3000):
    """Test fetching a single URL"""
    print(f"\n{'='*60}")
    print(f"Testing URL: {url}")
    print(f"{'='*60}")

    print(f"🌐 Fetching content (max {max_length} chars)...")
    content = fetch_reference_content(url, max_length=max_length)

    print(f"📄 Content length: {len(content)} characters")
    print(f"First 500 chars:\n{content[:500]}...")

    filepath = save_reference_content(url, content, output_dir)
    print(f"💾 Saved to: {filepath}")

    return content


def test_jsonl_references(jsonl_path: str, output_dir: Path, limit: int = None, max_length: int = 3000):
    """Test fetching all references from JSONL file"""
    print(f"\n{'='*60}")
    print(f"Testing references from: {jsonl_path}")
    print(f"Max length per reference: {max_length} chars")
    print(f"{'='*60}")

    # Load samples
    try:
        samples = load_example_jsonl(jsonl_path)
        print(f"✅ Loaded {len(samples)} samples")
    except Exception as e:
        print(f"❌ Failed to load JSONL: {e}")
        return

    # Process limit if specified
    if limit:
        samples = samples[:limit]
        print(f"📊 Processing first {limit} samples only")

    # Collect all references
    all_refs = []
    for sample in samples:
        if sample.input.references:
            for ref in sample.input.references:
                url = extract_url_from_reference(ref.text)
                if url:
                    all_refs.append({
                        "sample_id": sample.id,
                        "ref_id": ref.id,
                        "ref_text": ref.text,
                        "url": url
                    })

    print(f"\n📚 Found {len(all_refs)} references with URLs")

    # Fetch each reference
    results = []
    for idx, ref_info in enumerate(all_refs, 1):
        print(f"\n[{idx}/{len(all_refs)}] Sample: {ref_info['sample_id']}, Ref: {ref_info['ref_id']}")
        print(f"URL: {ref_info['url']}")

        try:
            content = fetch_reference_content(ref_info['url'], max_length=max_length)

            # Save to file
            ref_id_str = f"{ref_info['sample_id']}_ref{ref_info['ref_id']}"
            filepath = save_reference_content(
                ref_info['url'],
                content,
                output_dir,
                ref_id=ref_id_str
            )

            print(f"✅ Fetched {len(content)} chars → {filepath.name}")

            results.append({
                **ref_info,
                "content_length": len(content),
                "filepath": str(filepath),
                "success": True
            })
        except Exception as e:
            print(f"❌ Failed: {e}")
            results.append({
                **ref_info,
                "error": str(e),
                "success": False
            })

    # Save summary
    summary_path = output_dir / "fetch_summary.json"
    with summary_path.open("w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\n{'='*60}")
    print(f"📊 Summary:")
    print(f"  Total references: {len(all_refs)}")
    print(f"  Successful: {sum(1 for r in results if r.get('success', False))}")
    print(f"  Failed: {sum(1 for r in results if not r.get('success', False))}")
    print(f"  Summary saved to: {summary_path}")
    print(f"{'='*60}")


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Test reference content fetching from URLs"
    )
    parser.add_argument(
        "--url",
        help="Single URL to test"
    )
    parser.add_argument(
        "--jsonl",
        default="data/public_test.jsonl",
        help="JSONL file to process (default: data/public_test.jsonl)"
    )
    parser.add_argument(
        "--limit",
        type=int,
        help="Limit number of samples to process from JSONL"
    )
    parser.add_argument(
        "--output-dir",
        default="outputs/reference_fetch",
        help="Output directory for saved references (default: outputs/reference_fetch)"
    )
    parser.add_argument(
        "--max-length",
        type=int,
        default=3000,
        help="Maximum characters per reference (default: 3000, 0 for no limit)"
    )

    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = output_dir / timestamp

    print("="*60)
    print("Reference Content Fetch Test")
    print(f"Output directory: {output_dir}")
    print("="*60)

    if args.url:
        # Test single URL
        test_single_url(args.url, output_dir, args.max_length)
    else:
        # Test all references from JSONL
        test_jsonl_references(args.jsonl, output_dir, args.limit, args.max_length)


if __name__ == "__main__":
    main()
