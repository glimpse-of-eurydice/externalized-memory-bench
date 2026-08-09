"""Render extraction prompts from a cutoff-safe history payload."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .cutoff import payload_json


def render_extraction_prompt(
    template_path: str | Path,
    sample: dict[str, Any],
    source_case_id: str,
    cutoff_session: int,
) -> str:
    """Fill a versioned extraction template with only pre-cutoff history."""
    template = Path(template_path).read_text(encoding="utf-8")
    prompt = (
        template.replace("{SOURCE_CASE_ID}", source_case_id)
        .replace("{HISTORY_CUTOFF_SESSION}", str(cutoff_session))
        .replace("{HISTORY_JSON}", payload_json(sample, cutoff_session))
    )
    if "{HISTORY_JSON}" in prompt or "{SOURCE_CASE_ID}" in prompt:
        raise ValueError(f"Unresolved extraction prompt placeholder in {template_path}")
    return prompt
