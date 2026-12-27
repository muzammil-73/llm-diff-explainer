import json

from app.services.diff_parser import parse_diff
from app.services.llm_client import call_llm


def build_prompt(diff_text: str, metadata: dict) -> str:
    trimmed_diff = diff_text[:3000]
    return f"""You are a senior software engineer reviewing a git diff.

Here is structured metadata about the change:
- Files changed: {metadata['files_changed']}
- Lines added: {metadata['added_lines']}
- Lines removed: {metadata['removed_lines']}
- Risk keywords detected: {metadata['risk_keywords']}

Here is the raw diff (trimmed):
{trimmed_diff}

Return ONLY a JSON object with exactly these fields:
{{
  "summary": "one sentence description of what changed",
  "risk_level": "low, medium, or high",
  "key_changes": ["change 1", "change 2"],
  "reviewer_checks": ["check 1", "check 2"]
}}

Return only valid JSON. No extra text."""

def summarize_diff(diff_text: str) -> dict:
    metadata = parse_diff(diff_text)
    prompt = build_prompt(diff_text, metadata)
    raw_response = call_llm(prompt)
    cleaned = raw_response.strip().replace("```json", "").replace("```", "").strip()
    result = json.loads(cleaned)
    result["files_changed"] = len(metadata["files_changed"])
    result["added_lines"] = metadata["added_lines"]
    result["removed_lines"] = metadata["removed_lines"]
    result["risk_keywords"] = metadata["risk_keywords"]
    return result