#!/usr/bin/env python3
"""
Prompt Builder Module for LA-Bench 2025
Handles external prompt loading and reference fetching
"""

import re
from pathlib import Path
from typing import List, Set
from dataclasses import dataclass

try:
    import requests
    WEBFETCH_AVAILABLE = True
except ImportError:
    WEBFETCH_AVAILABLE = False
    print("⚠️ WebFetch機能にはrequestsが必要です")
    print("pip install requests でインストールしてください")


@dataclass
class Step:
    id: int
    text: str


@dataclass
class ReferenceEntry:
    id: int
    text: str


def load_prompt_template(template_path: str) -> str:
    """Load prompt template from file"""
    p = Path(template_path)
    if not p.exists():
        raise FileNotFoundError(f"Prompt template not found: {p}")
    return p.read_text(encoding="utf-8")


def fetch_reference_content(url: str, max_length: int = 8000) -> str:
    """
    Fetch content from URL using Jina AI Reader

    Args:
        url: URL to fetch
        max_length: Maximum length of content to return

    Returns:
        Markdown-formatted content or error message
    """
    if not WEBFETCH_AVAILABLE:
        return f"[WebFetch unavailable] {url}"

    try:
        # Use Jina AI Reader to fetch and convert to markdown
        jina_url = f"https://r.jina.ai/{url}"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Accept': 'text/plain'
        }
        response = requests.get(jina_url, headers=headers, timeout=30)
        response.raise_for_status()

        # Get markdown content
        text = response.text

        # Truncate if too long
        if len(text) > max_length:
            text = text[:max_length] + "\n... (truncated)"

        return text

    except Exception as e:
        return f"[Fetch error: {str(e)}] {url}"


def extract_url_from_reference(ref_text: str) -> str | None:
    """
    Extract URL from reference text

    Args:
        ref_text: Reference text that may contain URL

    Returns:
        Extracted URL or None
    """
    # Look for common URL patterns
    url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
    match = re.search(url_pattern, ref_text)
    return match.group(0) if match else None


def build_references_section(
    references: List[ReferenceEntry],
    fetch_web_content: bool = True
) -> str:
    """
    Build references section with optional web content fetching

    Args:
        references: List of reference entries
        fetch_web_content: Whether to fetch web content from URLs

    Returns:
        Formatted references section
    """
    if not references:
        return ""

    lines = ["\n【参考文献】"]

    for ref in references:
        lines.append(f"\n[{ref.id}] {ref.text}")

        if fetch_web_content:
            url = extract_url_from_reference(ref.text)
            if url:
                print(f"  🌐 Fetching: {url}")
                content = fetch_reference_content(url)
                lines.append(f"\n```\n{content}\n```")

    return "\n".join(lines)


def build_user_prompt(
    instruction: str,
    mandatory_objects: Set[str] = None,
    source_protocol_steps: List[Step] = None,
    expected_final_states: Set[str] = None,
    references: List[ReferenceEntry] = None,
    template_path: str = "prompts/user_prompt_template.md",
    fetch_web_content: bool = True
) -> str:
    """
    Build user prompt from template with dynamic content

    Args:
        instruction: Main experimental instruction
        mandatory_objects: Set of mandatory objects/materials
        source_protocol_steps: List of source protocol steps
        expected_final_states: Set of expected final states
        references: List of reference entries
        template_path: Path to user prompt template
        fetch_web_content: Whether to fetch web content from reference URLs

    Returns:
        Formatted user prompt
    """
    # Load template
    try:
        template = load_prompt_template(template_path)
    except FileNotFoundError:
        # Fallback to inline template
        template = """## 【実験指示】
{instruction}

{mandatory_objects_section}

{source_protocol_section}

{expected_final_states_section}

{references_section}"""

    # Build sections
    mandatory_objects_section = ""
    if mandatory_objects:
        mandatory_objects_section = "\n【使用する物品】\n" + "\n".join(
            f"- {obj}" for obj in sorted(mandatory_objects)
        )

    source_protocol_section = ""
    if source_protocol_steps:
        source_protocol_section = "\n【元プロトコルの手順（参考）】\n" + "\n".join(
            f"- {step.id}. {step.text}" for step in source_protocol_steps
        )

    expected_final_states_section = ""
    if expected_final_states:
        expected_final_states_section = "\n【期待される最終状態】\n" + "\n".join(
            f"- {state}" for state in sorted(expected_final_states)
        )

    references_section = ""
    if references:
        references_section = build_references_section(references, fetch_web_content)

    # Fill template
    prompt = template.format(
        instruction=instruction,
        mandatory_objects_section=mandatory_objects_section,
        source_protocol_section=source_protocol_section,
        expected_final_states_section=expected_final_states_section,
        references_section=references_section
    )

    return prompt


def build_system_prompt(system_prompt_path: str = "prompts/system_prompt.md") -> str:
    """
    Load system prompt from file

    Args:
        system_prompt_path: Path to system prompt file

    Returns:
        System prompt text
    """
    try:
        return load_prompt_template(system_prompt_path)
    except FileNotFoundError:
        # Fallback to basic system prompt
        return (
            "あなたは生命科学実験の専門家です。以下の Input を読み、"
            "日本語で実行可能な実験手順（procedure_steps）を返してください。"
            "制約: ステップ数は最大50、各ステップは10文以下、idは1から昇順。"
        )
