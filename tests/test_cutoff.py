import json

import pytest

from externalized_memory_bench.cutoff import (
    history_payload,
    history_turns,
    payload_json,
    validate_history_payload,
)
from externalized_memory_bench.prompting import EXPECTED_PLACEHOLDERS, render_extraction_prompt


@pytest.fixture
def sample():
    return {
        "sample_id": "fixture-1",
        "conversation": {
            "speaker_a": "A",
            "speaker_b": "B",
            "session_1": [
                {"dia_id": "D1:1", "speaker": "A", "text": "old-a"},
                {"dia_id": "D1:2", "speaker": "B", "text": "old-b"},
            ],
            "session_2": [
                {"dia_id": "D2:1", "speaker": "A", "text": "present-a"},
                {"dia_id": "D2:2", "speaker": "B", "text": "present-b"},
            ],
            "session_3": [
                {"dia_id": "D3:1", "speaker": "A", "text": "future-a"},
            ],
        },
        # These fields must never be inserted into the extractor prompt.
        "session_summary": {"session_3_summary": "future summary"},
        "observation": {"session_3_observation": "future observation"},
        "event_summary": {"events_session_3": ["future event"]},
        "qa": [{"question": "future question", "evidence": ["D3:1"]}],
    }


def test_history_turns_stop_at_cutoff(sample):
    turns = history_turns(sample["conversation"], cutoff_session=1)
    assert [turn["turn_id"] for turn in turns] == ["D1:1", "D1:2"]
    assert all("future" not in turn["text"] for turn in turns)


def test_payload_excludes_future_and_derived_fields(sample):
    payload = history_payload(sample, cutoff_session=1)
    encoded = payload_json(sample, cutoff_session=1)

    assert [turn["turn_id"] for turn in payload["turns"]] == ["D1:1", "D1:2"]
    assert "D2:1" not in encoded
    assert "D3:1" not in encoded
    assert "future summary" not in encoded
    assert "future observation" not in encoded
    assert "future event" not in encoded
    assert "future question" not in encoded


def test_post_cutoff_turn_is_rejected(sample):
    payload = history_payload(sample, cutoff_session=1)
    payload["turns"].append(
        {"session_index": 2, "turn_id": "D2:1", "speaker": "A", "text": "present-a"}
    )

    with pytest.raises(ValueError, match="post-cutoff"):
        validate_history_payload(payload, sample["conversation"])


def test_present_turn_cannot_be_in_history(sample):
    payload = history_payload(sample, cutoff_session=1)
    present_turn_id = "D2:1"
    assert present_turn_id not in {turn["turn_id"] for turn in payload["turns"]}


def test_payload_is_valid_json(sample):
    assert json.loads(payload_json(sample, cutoff_session=1))["history_cutoff_session"] == 1


def test_extraction_prompt_declares_all_required_placeholders():
    assert set(EXPECTED_PLACEHOLDERS) == {
        "{SOURCE_CASE_ID}",
        "{HISTORY_CUTOFF_SESSION}",
        "{HISTORY_JSON}",
    }


def test_extraction_prompt_rejects_missing_required_placeholder(sample, tmp_path):
    template_path = tmp_path / "incomplete.txt"
    template_path.write_text("{SOURCE_CASE_ID}\n{HISTORY_JSON}", encoding="utf-8")

    with pytest.raises(ValueError, match="missing required placeholders"):
        render_extraction_prompt(template_path, sample, "fixture-1", cutoff_session=1)


@pytest.mark.parametrize("template_name", [
    "extract_m1_witness_trace_v1.txt",
    "extract_m2_stable_profile_v1.txt",
    "extract_m3_temporal_profile_v1.txt",
])
def test_rendered_extraction_prompt_is_cutoff_safe(sample, template_name):
    prompt = render_extraction_prompt(
        f"prompts/{template_name}",
        sample,
        source_case_id="fixture-1",
        cutoff_session=1,
    )
    assert "D1:1" in prompt
    assert "D2:1" not in prompt
    assert "D3:1" not in prompt
    assert "future summary" not in prompt
    assert "{HISTORY_JSON}" not in prompt
