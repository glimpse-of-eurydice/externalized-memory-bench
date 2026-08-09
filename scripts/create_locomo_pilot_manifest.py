"""Create the deterministic, ID-only LoCoMo pilot manifest.

The raw LoCoMo file stays under gitignored ``data/raw/``. The committed
manifest records only source IDs, session cutoffs, and the source hash so that
the pilot can be reproduced without redistributing the full source text.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

# Make the documented direct invocation work from a fresh checkout without
# requiring an editable install or a caller-managed PYTHONPATH.
REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from externalized_memory_bench.io import write_jsonl


SOURCE_REPO = "https://github.com/snap-research/locomo"
SOURCE_FILE = "data/locomo10.json"
SOURCE_REPO_COMMIT = "3eb6f2c585f5e1699204e3c3bdf7adc5c28cb376"
SELECTION_RULE = (
    "For each source conversation, choose cutoffs at floor(n_sessions/2) "
    "and n_sessions-2; use the first turn of the immediately following "
    "session as the held-out present interaction."
)


def source_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def ordered_sessions(conversation: dict[str, Any]) -> list[tuple[int, str]]:
    sessions = []
    for key in conversation:
        if key.startswith("session_") and key[len("session_") :].isdigit():
            sessions.append((int(key.split("_")[1]), key))
    return sorted(sessions)


def validate_session_sequence(sample_id: str, sessions: list[tuple[int, str]]) -> None:
    indices = [index for index, _ in sessions]
    expected = list(range(1, len(sessions) + 1))
    if indices != expected:
        raise ValueError(
            f"{sample_id} session keys must be contiguous session_1..session_{len(sessions)}; "
            f"got {[key for _, key in sessions]}"
        )


def build_manifest(raw_path: Path) -> list[dict[str, Any]]:
    data = json.loads(raw_path.read_text(encoding="utf-8"))
    if not isinstance(data, list) or len(data) != 10:
        raise ValueError(f"Expected the released 10-conversation LoCoMo file, got {len(data)} rows")

    file_hash = source_sha256(raw_path)
    manifest: list[dict[str, Any]] = []
    for sample in data:
        sample_id = sample["sample_id"]
        sessions = ordered_sessions(sample["conversation"])
        n_sessions = len(sessions)
        if n_sessions < 3:
            raise ValueError(f"{sample_id} has too few sessions for two cutoffs")
        validate_session_sequence(sample_id, sessions)

        cutoff_indices = sorted({n_sessions // 2, n_sessions - 2})
        for cutoff_index in cutoff_indices:
            present_index = cutoff_index + 1
            present_key = sessions[present_index - 1][1]
            present_turn = sample["conversation"][present_key][0]
            manifest.append(
                {
                    "case_id": f"locomo_{sample_id}_cutoff_{cutoff_index:02d}",
                    "dataset": "LoCoMo",
                    "source_repo": SOURCE_REPO,
                    "source_repo_commit": SOURCE_REPO_COMMIT,
                    "source_file": SOURCE_FILE,
                    "source_file_sha256": file_hash,
                    "source_sample_id": sample_id,
                    "source_speaker_a": sample["conversation"].get("speaker_a"),
                    "source_speaker_b": sample["conversation"].get("speaker_b"),
                    "history_cutoff_session": cutoff_index,
                    "history_session_count": cutoff_index,
                    "present_session": present_index,
                    "present_turn_id": present_turn["dia_id"],
                    "present_speaker": present_turn["speaker"],
                    "present_turn_position": 1,
                    "future_session_count": n_sessions - present_index,
                    "selection_rule": SELECTION_RULE,
                }
            )
    return sorted(manifest, key=lambda row: row["case_id"])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw", type=Path, default=Path("data/raw/locomo10.json"))
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/manifests/locomo_pilot.jsonl"),
    )
    args = parser.parse_args()
    rows = build_manifest(args.raw)
    write_jsonl(args.output, rows)
    print(f"Wrote {len(rows)} cases to {args.output}")
    print(f"Source SHA-256: {rows[0]['source_file_sha256']}")


if __name__ == "__main__":
    main()
