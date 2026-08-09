"""Render extraction prompts from a cutoff-safe history payload."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .cutoff import payload_json

EXPECTED_PLACEHOLDERS = (
    "{SOURCE_CASE_ID}",
    "{HISTORY_CUTOFF_SESSION}",
    "{HISTORY_JSON}",
)


def render_extraction_prompt(
    template_path: str | Path,
    sample: dict[str, Any],
    source_case_id: str,
    cutoff_session: int,
) -> str:
    """Fill a versioned extraction template with only pre-cutoff history."""
    template = Path(template_path).read_text(encoding="utf-8")
    missing = [placeholder for placeholder in EXPECTED_PLACEHOLDERS if placeholder not in template]
    if missing:
        raise ValueError(
            f"Extraction prompt template is missing required placeholders in {template_path}: "
            f"{', '.join(missing)}"
        )
    prompt = (
        template.replace("{SOURCE_CASE_ID}", source_case_id)
        .replace("{HISTORY_CUTOFF_SESSION}", str(cutoff_session))
        .replace("{HISTORY_JSON}", payload_json(sample, cutoff_session))
    )
    unresolved = [placeholder for placeholder in EXPECTED_PLACEHOLDERS if placeholder in prompt]
    if unresolved:
        raise ValueError(
            f"Unresolved extraction prompt placeholders in {template_path}: {', '.join(unresolved)}"
        )
    return prompt
