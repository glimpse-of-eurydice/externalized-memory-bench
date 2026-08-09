"""Cutoff-safe construction of conversation-history prompts."""

from __future__ import annotations

import json
from typing import Any


def ordered_session_keys(conversation: dict[str, Any]) -> list[str]:
    """Return only numbered dialogue sessions in chronological order."""
    sessions = [
        key
        for key in conversation
        if key.startswith("session_") and key[len("session_") :].isdigit()
    ]
    return sorted(sessions, key=lambda key: int(key.split("_")[1]))


def history_turns(conversation: dict[str, Any], cutoff_session: int) -> list[dict[str, Any]]:
    """Return turns from sessions at or before the cutoff, preserving IDs."""
    session_keys = ordered_session_keys(conversation)
    if not session_keys:
        raise ValueError("Conversation has no numbered sessions")
    if cutoff_session < 1 or cutoff_session >= len(session_keys):
        raise ValueError(
            f"cutoff_session must be between 1 and {len(session_keys) - 1}, got {cutoff_session}"
        )

    turns: list[dict[str, Any]] = []
    for session_key in session_keys:
        session_index = int(session_key.split("_")[1])
        if session_index > cutoff_session:
            break
        for turn in conversation[session_key]:
            turns.append(
                {
                    "session_index": session_index,
                    "turn_id": turn["dia_id"],
                    "speaker": turn["speaker"],
                    "text": turn["text"],
                }
            )
    return turns


def history_payload(
    sample: dict[str, Any],
    cutoff_session: int,
) -> dict[str, Any]:
    """Build the only history payload permitted in an extraction prompt.

    Deliberately excludes ``qa``, ``event_summary``, ``observation``,
    ``session_summary``, images, and all sessions after the cutoff. Those fields
    can contain cross-session or future information that would invalidate the
    representation comparison.
    """
    conversation = sample["conversation"]
    turns = history_turns(conversation, cutoff_session)
    payload = {
        "source_sample_id": sample["sample_id"],
        "history_cutoff_session": cutoff_session,
        "turns": turns,
    }
    validate_history_payload(payload, conversation)
    return payload


def validate_history_payload(
    payload: dict[str, Any],
    conversation: dict[str, Any],
) -> None:
    """Reject a payload containing a post-cutoff or unknown turn ID."""
    cutoff = payload["history_cutoff_session"]
    allowed = {
        turn["turn_id"]
        for turn in history_turns(conversation, cutoff)
    }
    payload_ids = {turn["turn_id"] for turn in payload.get("turns", [])}
    if not payload_ids <= allowed:
        extra = sorted(payload_ids - allowed)
        raise ValueError(f"History payload contains post-cutoff or unknown turn IDs: {extra}")
    for turn in payload.get("turns", []):
        if turn["session_index"] > cutoff:
            raise ValueError(
                f"History payload contains session {turn['session_index']} after cutoff {cutoff}"
            )


def payload_json(sample: dict[str, Any], cutoff_session: int) -> str:
    """Serialize a cutoff-safe payload for insertion into an extraction prompt."""
    return json.dumps(
        history_payload(sample, cutoff_session),
        ensure_ascii=False,
        sort_keys=True,
        indent=2,
    )
