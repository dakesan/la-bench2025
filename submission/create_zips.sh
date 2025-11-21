#!/bin/bash
# 提出用zipファイル作成スクリプト

# 共通ファイル
COMMON_FILES=(
    "src/single-prompt/prompt_builder.py"
    "prompts/system_prompt_v3.md"
    "prompts/user_prompt_template.md"
    "pyproject.toml"
    "uv.lock"
)

# Gemini版のzip作成
echo "Creating gemini submission zip..."
zip -r submission/gemini_submission.zip \
    src/single-prompt/baseline-gemini.py \
    "${COMMON_FILES[@]}" \
    -x "*.pyc" "__pycache__/*" "*.DS_Store"

# GPT5.1版のzip作成
echo "Creating GPT5.1 submission zip..."
zip -r submission/gpt5.1_submission.zip \
    src/single-prompt/baseline-gpt5.1.py \
    "${COMMON_FILES[@]}" \
    -x "*.pyc" "__pycache__/*" "*.DS_Store"

echo "Done! Created:"
echo "  - submission/gemini_submission.zip"
echo "  - submission/gpt5.1_submission.zip"
