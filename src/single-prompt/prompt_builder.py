#!/usr/bin/env python3
"""
Prompt Builder Module for LA-Bench 2025
Handles external prompt loading and reference fetching
"""

import re
import json
from pathlib import Path
from typing import List, Set, Dict, Any, Optional
from dataclasses import dataclass, field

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


@dataclass
class ExampleInput:
    instruction: str
    mandatory_objects: Set[str] = field(default_factory=set)
    source_protocol_steps: List[Step] = field(default_factory=list)
    expected_final_states: Set[str] = field(default_factory=set)
    references: List[ReferenceEntry] = field(default_factory=list)


@dataclass
class ExampleOutput:
    procedure_steps: List[Step] = field(default_factory=list)


@dataclass
class Measurement:
    specific_criteria: Dict[str, int] = field(default_factory=dict)


@dataclass
class ExampleSample:
    id: str
    input: ExampleInput
    output: ExampleOutput
    measurement: Optional[Measurement] = None


def load_prompt_template(template_path: str) -> str:
    """Load prompt template from file"""
    p = Path(template_path)
    if not p.exists():
        raise FileNotFoundError(f"Prompt template not found: {p}")
    return p.read_text(encoding="utf-8")


def fetch_reference_content(url: str, max_length: int = 3000) -> str:
    """
    Fetch content from URL using Jina AI Reader

    Args:
        url: URL to fetch
        max_length: Maximum length of content to return (default: 3000 chars)
                   Set to 0 for no limit (not recommended - may cause long delays)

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

        # Truncate if too long (unless max_length is 0)
        if max_length > 0 and len(text) > max_length:
            text = text[:max_length] + "\n\n... (truncated for length)"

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
    fetch_web_content: bool = True,
    max_reference_length: int = 3000
) -> str:
    """
    Build references section with optional web content fetching

    Args:
        references: List of reference entries
        fetch_web_content: Whether to fetch web content from URLs
        max_reference_length: Maximum length per reference (default: 3000 chars)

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
                print(f"  🌐 Fetching: {url} (max {max_reference_length} chars)")
                content = fetch_reference_content(url, max_length=max_reference_length)
                lines.append(f"\n```\n{content}\n```")

    return "\n".join(lines)


def build_user_prompt(
    instruction: str,
    mandatory_objects: Set[str] = None,
    source_protocol_steps: List[Step] = None,
    expected_final_states: Set[str] = None,
    references: List[ReferenceEntry] = None,
    template_path: str = "prompts/user_prompt_template.md",
    fetch_web_content: bool = True,
    max_reference_length: int = 3000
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
        max_reference_length: Maximum length per reference (default: 3000 chars)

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
        references_section = build_references_section(
            references,
            fetch_web_content,
            max_reference_length
        )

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


# ============================================================================
# Data Loading Helpers
# ============================================================================


def _to_set(x):
    """Convert to set"""
    return set(x) if isinstance(x, (list, set, tuple)) else set()


def _to_list(x):
    """Convert to list"""
    return list(x) if isinstance(x, (list, set, tuple)) else (x if isinstance(x, list) else [])


def _to_steps(x) -> List[Step]:
    """Convert to list of Step objects"""
    steps: List[Step] = []
    arr = _to_list(x)
    if not arr:
        return steps
    if isinstance(arr[0], dict):
        for it in arr:
            try:
                sid = int(it.get("id", len(steps) + 1))
            except Exception:
                sid = len(steps) + 1
            steps.append(Step(id=sid, text=str(it.get("text", "")).strip()))
    else:
        for idx, s in enumerate(arr, start=1):
            steps.append(Step(id=idx, text=str(s).strip()))
    return steps


def _to_references(x) -> List[ReferenceEntry]:
    """Convert to list of ReferenceEntry objects"""
    refs: List[ReferenceEntry] = []
    arr = _to_list(x)
    if not arr:
        return refs
    if isinstance(arr[0], dict):
        for it in arr:
            try:
                rid = int(it.get("id", len(refs) + 1))
            except Exception:
                rid = len(refs) + 1
            refs.append(ReferenceEntry(id=rid, text=str(it.get("text", "")).strip()))
    else:
        for idx, ref in enumerate(arr, start=1):
            refs.append(ReferenceEntry(id=idx, text=str(ref).strip()))
    return refs


def parse_sample(obj: Dict[str, Any]) -> ExampleSample:
    """
    Parse sample from JSON object

    Args:
        obj: JSON object containing sample data

    Returns:
        ExampleSample object
    """
    sid = obj.get("id") or obj.get("sample_id") or "unknown"
    i = obj.get("input", {})
    o = obj.get("output", {})
    m = obj.get("measurement", {})

    # Measurement.specific_criteria を dict に正規化（list形式も許容）
    sc_raw = m.get("specific_criteria", {})
    sc: Dict[str, int] = {}
    if isinstance(sc_raw, dict):
        for k, v in sc_raw.items():
            try:
                sc[str(k)] = int(v)
            except Exception:
                pass
    elif isinstance(sc_raw, list):
        for it in sc_raw:
            try:
                k = it.get("item")
                v = int(it.get("score", 0))
                if k:
                    sc[str(k)] = v
            except Exception:
                pass

    sample = ExampleSample(
        id=str(sid),
        input=ExampleInput(
            instruction=str(i.get("instruction", "")).strip(),
            mandatory_objects=_to_set(i.get("mandatory_objects", [])),
            source_protocol_steps=_to_steps(i.get("source_protocol_steps", [])),
            expected_final_states=_to_set(i.get("expected_final_states", [])),
            references=_to_references(i.get("references", [])),
        ),
        output=ExampleOutput(procedure_steps=_to_steps(o.get("procedure_steps", []))),
        measurement=Measurement(specific_criteria=sc) if sc else None,
    )
    return sample


def load_example_jsonl(path: str):
    """
    Load samples from JSONL file

    Args:
        path: Path to JSONL file

    Returns:
        List of ExampleSample objects
    """
    samples = []
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"JSONL not found: {p}")
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except Exception as e:
            print(f"⚠️ JSONL parse error: {e}")
            continue
        samples.append(parse_sample(obj))
    return samples
