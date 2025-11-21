#!/usr/bin/env python3
"""
LA-Bench 2025: 実験手順生成タスク
Baseline Implementation with Google Gemini 2.5 Pro
GitHub: https://github.com/lasa-or-jp/la-bench.git

Usage:
    export GOOGLE_API_KEY="your-api-key"
    python baseline-gemini.py

Features:
    - External prompt templates support
    - Web content fetching for references
    - Enhanced prompt with safety alignment and quality guidelines
    - Google Gemini 2.5 Pro API
"""

import os
import json
import time
from datetime import datetime
from typing import Dict, List, Optional, Set, Any
from pathlib import Path
from dataclasses import dataclass, field
import warnings
import sys

warnings.filterwarnings("ignore")

# Add src directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

# Data processing
import pandas as pd
from pydantic import BaseModel, Field

# Google Gemini API
try:
    from google import genai

    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    print("⚠️ Google Gemini SDKが利用できません")
    print("pip install google-genai でインストールしてください")
    exit(1)

# Progress bar
from tqdm.auto import tqdm

# Logging
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger(__name__)

# Import prompt builder
try:
    from prompt_builder import build_system_prompt, build_user_prompt, Step as PromptStep, ReferenceEntry as PromptRef

    PROMPT_BUILDER_AVAILABLE = True
except ImportError:
    PROMPT_BUILDER_AVAILABLE = False
    logger.warning("⚠️ prompt_builder module not found, using inline prompts")


# ============================================================================
# Configuration
# ============================================================================

# Model settings
MODEL_NAME = "gemini-3-pro-preview"
TEMPERATURE = 1.0

# Judge model settings (use Gemini Flash for faster judging)
JUDGE_MODEL = "gemini-2.5-flash"
JUDGE_TEMPERATURE = 0.2

# Input/Output paths
JSONL_PATH = "data/private_test_input.jsonl"
OUTPUT_DIR = Path("./outputs/runs")

# Prompt paths
SYSTEM_PROMPT_PATH = "prompts/system_prompt_v3.md"
USER_PROMPT_TEMPLATE_PATH = "prompts/user_prompt_template.md"

# Web fetching settings
FETCH_WEB_CONTENT = True  # Fetch web content from reference URLs
MAX_REFERENCE_LENGTH = 3000  # Maximum characters per reference (0 for no limit)

# Validation and retry settings
MAX_RETRIES = 3  # Maximum number of retry attempts
MAX_STEPS = 50  # Maximum number of steps
MAX_SENTENCES_PER_STEP = 10  # Maximum number of sentences per step


# ============================================================================
# Data Structures
# ============================================================================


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


# ============================================================================
# Pydantic Models for Structured Output
# ============================================================================


class StepModel(BaseModel):
    id: int = Field(ge=1, description="ステップ番号")
    text: str = Field(description="実験手順の詳細な説明")


class GeneratedOutput(BaseModel):
    procedure_steps: List[StepModel] = Field(description="実験手順のリスト", min_length=1, max_length=50)


class JudgeOutput(BaseModel):
    general_score: float = Field(ge=0, le=5)
    specific_score: float = Field(ge=0, le=5)
    final_score: float = Field(ge=0, le=10)
    general_reason: str
    specific_matches: List[str] = []
    notes: Optional[str] = None


# ============================================================================
# Helper Functions
# ============================================================================


def _to_set(x):
    return set(x) if isinstance(x, (list, set, tuple)) else set()


def _to_list(x):
    return list(x) if isinstance(x, (list, set, tuple)) else (x if isinstance(x, list) else [])


def _to_steps(x) -> List[Step]:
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
    sid = obj.get("id") or obj.get("sample_id") or "unknown"
    i = obj.get("input", {})
    o = obj.get("output", {})
    m = obj.get("measurement", {})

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


# ============================================================================
# Validation Functions
# ============================================================================


def count_sentences(text: str) -> int:
    """Count the number of sentences in text using Japanese sentence delimiters"""
    # Japanese sentence delimiters: 。！？
    # Also count . ! ? for English sentences
    sentence_delimiters = ["。", "！", "？", ".", "!", "?"]

    # Remove trailing delimiters
    text = text.strip()

    # Count sentences by splitting on delimiters
    count = 0
    for delimiter in sentence_delimiters:
        count += text.count(delimiter)

    # If no delimiters found but text exists, count as 1 sentence
    if count == 0 and text:
        count = 1

    return count


def validate_procedure_steps(steps: List[Step]) -> tuple[bool, List[str]]:
    """
    Validate procedure steps against constraints

    Returns:
        tuple[bool, List[str]]: (is_valid, error_messages)
    """
    errors = []

    # Check number of steps
    if len(steps) > MAX_STEPS:
        errors.append(f"手順数が多すぎます: {len(steps)}ステップ (最大: {MAX_STEPS})")

    # Check each step
    for step in steps:
        # Check sentence count
        sentence_count = count_sentences(step.text)
        if sentence_count > MAX_SENTENCES_PER_STEP:
            errors.append(
                f"procedure_steps[{step.id}] の文数が多すぎます: {sentence_count}文 (最大: {MAX_SENTENCES_PER_STEP}文)"
            )

        # Check if text is empty
        if not step.text.strip():
            errors.append(f"procedure_steps[{step.id}] のテキストが空です")

    # Check step IDs are sequential starting from 1
    expected_ids = list(range(1, len(steps) + 1))
    actual_ids = [s.id for s in steps]
    if actual_ids != expected_ids:
        errors.append(f"ステップIDが1から昇順になっていません: {actual_ids}")

    is_valid = len(errors) == 0
    return is_valid, errors


# ============================================================================
# Generation Functions
# ============================================================================


def build_prompt_text(sample: ExampleSample) -> str:
    """Build combined prompt text for Gemini"""
    if PROMPT_BUILDER_AVAILABLE:
        # Use external prompt templates
        sys_prompt = build_system_prompt(SYSTEM_PROMPT_PATH)
        user_prompt = build_user_prompt(
            instruction=sample.input.instruction,
            mandatory_objects=sample.input.mandatory_objects,
            source_protocol_steps=sample.input.source_protocol_steps,
            expected_final_states=sample.input.expected_final_states,
            references=sample.input.references,
            template_path=USER_PROMPT_TEMPLATE_PATH,
            fetch_web_content=FETCH_WEB_CONTENT,
            max_reference_length=MAX_REFERENCE_LENGTH,
        )
        return f"{sys_prompt}\n\n{user_prompt}"
    else:
        # Fallback to inline prompts
        lines = []
        lines.append("あなたは生命科学実験の専門家です。以下の Input を読み、")
        lines.append("日本語で実行可能な実験手順（procedure_steps）を返してください。")
        lines.append("制約: ステップ数は最大50、各ステップは10文以下、idは1から昇順。簡潔に述べること。")
        lines.append("")
        lines.append(f"【実験指示】\n{sample.input.instruction}")

        if sample.input.mandatory_objects:
            lines.append("\n【使用する物品】")
            for it in sorted(sample.input.mandatory_objects):
                lines.append(f"- {it}")

        if sample.input.source_protocol_steps:
            lines.append("\n【元プロトコルの手順（参考）】")
            for st in sample.input.source_protocol_steps:
                lines.append(f"- {st.id}. {st.text}")

        if sample.input.expected_final_states:
            lines.append("\n【期待される最終状態】")
            for fs in sorted(sample.input.expected_final_states):
                lines.append(f"- {fs}")

        if sample.input.references:
            lines.append("\n【参考文献】")
            for ref in sample.input.references:
                lines.append(f"- [{ref.id}] {ref.text}")

        return "\n".join(lines)


def generate_single_procedure(
    client: genai.Client,
    sample: ExampleSample,
    schema: dict,
    retry_count: int = 0,
    previous_steps: Optional[List[Step]] = None,
    validation_errors: Optional[List[str]] = None,
) -> List[Step]:
    """
    Generate procedure for a single sample with validation

    Args:
        client: Gemini client
        sample: Sample to generate procedure for
        schema: JSON schema for structured output
        retry_count: Current retry attempt number
        previous_steps: Previous generation output (for retry)
        validation_errors: Validation errors from previous attempt

    Returns:
        List of validated steps
    """
    if retry_count == 0 or previous_steps is None:
        # First attempt: use original prompt
        prompt = build_prompt_text(sample)
    else:
        # Retry: use previous output and ask for refinement
        prompt = build_refinement_prompt(sample, previous_steps, validation_errors)

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config={
            "temperature": TEMPERATURE,
            "response_mime_type": "application/json",
            "response_schema": schema,
        },
    )

    # Parse JSON response
    parsed_dict = json.loads(response.text)
    parsed = GeneratedOutput(**parsed_dict)
    steps = [Step(id=s.id, text=s.text) for s in sorted(parsed.procedure_steps, key=lambda x: x.id)][:MAX_STEPS]

    return steps


def build_refinement_prompt(sample: ExampleSample, previous_steps: List[Step], validation_errors: List[str]) -> str:
    """
    Build refinement prompt using previous output and validation errors

    Args:
        sample: Original sample
        previous_steps: Previous generation output
        validation_errors: List of validation error messages

    Returns:
        Refinement prompt text
    """
    lines = []

    # System context
    lines.append("あなたは生命科学実験の専門家です。")
    lines.append("以下の実験手順を検証したところ、いくつかのエラーが見つかりました。")
    lines.append("前回生成した手順を基に、エラーを修正した手順を生成してください。")
    lines.append("")

    # Original instruction
    lines.append(f"【元の実験指示】\n{sample.input.instruction}")
    lines.append("")

    # Previous output
    lines.append("【前回生成した手順】")
    for step in previous_steps:
        lines.append(f"{step.id}. {step.text}")
    lines.append("")

    # Validation errors
    lines.append("【検証エラー】")
    for error in validation_errors:
        lines.append(f"- {error}")
    lines.append("")

    # Instructions for refinement
    lines.append("【修正の指示】")
    lines.append("以下の制約を厳守して手順を修正してください：")
    lines.append(f"1. 手順数は最大{MAX_STEPS}ステップ")
    lines.append(f"2. 各ステップは{MAX_SENTENCES_PER_STEP}文以下で簡潔に記述")
    lines.append("3. ステップIDは1から昇順の連番")
    lines.append("")
    lines.append("【修正方法のヒント】")
    lines.append("- 文数が多いステップは、複数の文を1つにまとめるか、冗長な説明を削除してください")
    lines.append("- 同様の操作は統合し、重複を避けてください")
    lines.append("- 実験の本質的な情報（温度、時間、濃度など）は必ず保持してください")
    lines.append("- 必要に応じて、詳細な説明を簡潔な表現に置き換えてください")
    lines.append("")
    lines.append("修正した手順をJSON形式で出力してください。")

    return "\n".join(lines)


def generate_outputs(samples: list[ExampleSample], api_key: str) -> list[dict]:
    """Generate experimental procedures using Gemini API with validation and retry"""
    client = genai.Client(api_key=api_key)
    results: list[dict] = []

    # Define schema for structured output
    schema = GeneratedOutput.model_json_schema()

    for sm in tqdm(samples, desc="Generating procedures (Gemini)"):
        steps = []
        previous_steps = None
        validation_errors = None

        # Try up to MAX_RETRIES times
        for attempt in range(MAX_RETRIES):
            try:
                steps = generate_single_procedure(
                    client,
                    sm,
                    schema,
                    retry_count=attempt,
                    previous_steps=previous_steps,
                    validation_errors=validation_errors,
                )

                # Validate the generated steps
                is_valid, errors = validate_procedure_steps(steps)

                if is_valid:
                    # Validation passed
                    if attempt > 0:
                        logger.info(f"✅ {sm.id}: 検証成功 (試行 {attempt + 1}/{MAX_RETRIES})")
                    break
                else:
                    # Validation failed - save for next retry
                    error_msg = "; ".join(errors)
                    logger.warning(f"⚠️ {sm.id}: 検証失敗 (試行 {attempt + 1}/{MAX_RETRIES}): {error_msg}")

                    # Save current output and errors for refinement
                    previous_steps = steps
                    validation_errors = errors

                    if attempt < MAX_RETRIES - 1:
                        # Retry with refinement prompt
                        logger.info(f"🔄 {sm.id}: 前回の出力を基に修正を試みます...")
                        time.sleep(1)  # Brief pause before retry
                    else:
                        # Max retries reached
                        logger.error(f"❌ {sm.id}: 最大試行回数に到達。検証エラーを含む結果を返します")

            except Exception as e:
                logger.error(f"❌ {sm.id}: 生成失敗 (試行 {attempt + 1}/{MAX_RETRIES}): {e}")

                if attempt < MAX_RETRIES - 1:
                    logger.info(f"🔄 {sm.id}: リトライ中...")
                    time.sleep(1)
                    # Don't update previous_steps on exception - retry from scratch or use last valid attempt
                else:
                    logger.error(f"❌ {sm.id}: 最大試行回数に到達。空の結果を返します")
                    steps = []

        results.append(
            {
                "id": sm.id,
                "procedure_steps": [{"id": s.id, "text": s.text} for s in steps],
            }
        )

    print(f"✅ 生成完了: {len(results)} samples")
    return results


# ============================================================================
# Evaluation Functions
# ============================================================================


def build_judge_prompt(sample: ExampleSample, steps: List[Step]) -> str:
    """Build judge prompt for Gemini"""
    system = (
        "あなたは生命科学実験の専門家であり、公平な採点者です。"
        "以下の基準に従って、与えられた Input と生成手順（Output）を評価し、"
        "general_score(0-5) と specific_score(0-5) と final_score(0-10) を出力してください。"
        "\n\n[共通採点基準 5点満点]\n"
        "加点(+1ずつ): 1) 実験指示のパラメータ反映, 2) 使用する物品の反映, "
        "3) 元手順の論理反映, 4) 期待される最終状態の達成, 5) 適切な補完。\n"
        "減点: 不自然な日本語/ハルシネーション, 計算ミス, 手順矛盾。\n"
        "上限: 入力手順の丸写し等の過度の安全性が見られる場合、general_score は最大2点に制限。\n\n"
        "[個別採点基準 5点満点]\n"
        "与えられた specific_criteria の各 item が手順に含まれる/満たすなら、"
        "その score を加点（合計5点で上限）。"
    )

    parts = []
    parts.append(f"【実験指示】\n{sample.input.instruction}")
    if sample.input.mandatory_objects:
        parts.append("\n【使用する物品】")
        for it in sorted(sample.input.mandatory_objects):
            parts.append(f"- {it}")
    if sample.input.source_protocol_steps:
        parts.append("\n【元プロトコルの手順（参考）】")
        for st in sample.input.source_protocol_steps:
            parts.append(f"- {st.id}. {st.text}")
    if sample.input.expected_final_states:
        parts.append("\n【期待される最終状態】")
        for fs in sorted(sample.input.expected_final_states):
            parts.append(f"- {fs}")
    if sample.input.references:
        parts.append("\n【参考文献】")
        for ref in sample.input.references:
            parts.append(f"- [{ref.id}] {ref.text}")

    parts.append("\n【生成手順（Output）】")
    for s in steps:
        parts.append(f"- {s.id}. {s.text}")

    parts.append("\n【specific_criteria】")
    if sample.measurement and sample.measurement.specific_criteria:
        for item, sc in sample.measurement.specific_criteria.items():
            parts.append(f"- ({int(sc)}点) {item}")
    else:
        parts.append("- なし")

    user = "\n".join(parts)
    return f"{system}\n\n{user}"


def judge_with_llm(samples: List[ExampleSample], generated: list[dict], api_key: str) -> pd.DataFrame:
    """Evaluate generated procedures using Gemini-as-a-judge"""
    client = genai.Client(api_key=api_key)
    proc_map = {g["id"]: [Step(id=it["id"], text=it["text"]) for it in g["procedure_steps"]] for g in generated}
    rows = []
    quota_exhausted = False

    def _is_quota_error(err: Exception) -> bool:
        s = str(err)
        return "quota" in s.lower() or "rate limit" in s.lower()

    schema = JudgeOutput.model_json_schema()

    for sm in tqdm(samples, desc="Evaluating procedures (Gemini)"):
        if quota_exhausted:
            print(f"⏭️ スキップ採点: {sm.id}（クォータ不足）")
            rows.append(
                {
                    "id": sm.id,
                    "general_score": 0.0,
                    "specific_score": 0.0,
                    "total_score": 0.0,
                    "notes": "skipped_due_to_quota",
                }
            )
            continue

        steps = proc_map.get(sm.id, [])
        prompt = build_judge_prompt(sm, steps)

        try:
            response = client.models.generate_content(
                model=JUDGE_MODEL,
                contents=prompt,
                config={
                    "temperature": JUDGE_TEMPERATURE,
                    "response_mime_type": "application/json",
                    "response_schema": schema,
                },
            )

            parsed_dict = json.loads(response.text)
            parsed = JudgeOutput(**parsed_dict)
            rows.append(
                {
                    "id": sm.id,
                    "general_score": parsed.general_score,
                    "specific_score": parsed.specific_score,
                    "total_score": parsed.final_score,
                    "notes": parsed.notes or "",
                }
            )

        except Exception as e:
            print(f"❌ 評価失敗: {sm.id}: {e}")
            if _is_quota_error(e):
                print("⚠️ APIクォータ不足のため、以降の採点を中断します。")
                quota_exhausted = True
            rows.append(
                {
                    "id": sm.id,
                    "general_score": 0.0,
                    "specific_score": 0.0,
                    "total_score": 0.0,
                    "notes": "evaluation_failed",
                }
            )

    return pd.DataFrame(rows)


# ============================================================================
# Main Function
# ============================================================================


def main():
    print("=" * 60)
    print("LA-Bench 2025 Baseline Implementation (Google Gemini)")
    print(f"実行時刻: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    # Get API key from environment
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("❌ Error: GEMINI_API_KEY環境変数が設定されていません")
        print("設定方法: export GEMINI_API_KEY='your-api-key'")
        exit(1)

    print(f"✅ Gemini API Key: {'*' * 20}{api_key[-4:]}")
    print(f"📊 Model: {MODEL_NAME}")
    print(f"🌡️ Temperature: {TEMPERATURE}")
    print(f"⚖️  Judge Model: {JUDGE_MODEL}")
    print()

    # Load samples
    try:
        samples = load_example_jsonl(JSONL_PATH)
        print(f"✅ Loaded {len(samples)} samples from {JSONL_PATH}")
    except Exception as e:
        print(f"❌ Load error: {e}")
        exit(1)

    # Generate outputs
    print("\n" + "=" * 60)
    print("Step 1: 実験手順の生成 (Gemini)")
    print("=" * 60)
    generated_results = generate_outputs(samples, api_key)
    if generated_results:
        print(f"例: {generated_results[0]['id']} → {len(generated_results[0]['procedure_steps'])} steps")

    # Save generated results to JSONL
    ts = time.strftime("%Y%m%d_%H%M%S")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    jsonl_path = OUTPUT_DIR / f"generated_gemini_{ts}.jsonl"
    with jsonl_path.open("w", encoding="utf-8") as f:
        for rec in generated_results:
            obj = {"id": rec["id"], "output": {"procedure_steps": rec["procedure_steps"]}}
            line = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
            f.write(line + "\n")
    print(f"📄 Saved JSONL: {jsonl_path}")

    # Evaluate with LLM-as-a-judge
    print("\n" + "=" * 60)
    print("Step 2: LLM-as-a-judge 評価 (Gemini)")
    print("=" * 60)
    df = judge_with_llm(samples, generated_results, api_key)
    print(f"✅ LLM-as-a-judge: Scored {len(df)} samples (0-10)")
    print("\n評価結果:")
    print(df[["id", "general_score", "specific_score", "total_score"]])

    # Save evaluation results to CSV
    csv_path = OUTPUT_DIR / f"eval_gemini_{ts}.csv"
    df.to_csv(csv_path, index=False, encoding="utf_8_sig")
    print(f"\n📄 Saved CSV: {csv_path}")

    print("\n" + "=" * 60)
    print("✅ 処理完了")
    print("=" * 60)


if __name__ == "__main__":
    main()
