import json
import importlib.util
from pathlib import Path

import pytest

SCRIPT_PATH = Path(__file__).parents[1] / "scripts" / "create_locomo_pilot_manifest.py"
SPEC = importlib.util.spec_from_file_location("create_locomo_pilot_manifest", SCRIPT_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)
build_manifest = MODULE.build_manifest


def test_manifest_rejects_noncontiguous_sessions(tmp_path):
    raw_path = tmp_path / "locomo.json"
    raw_path.write_text(
        json.dumps(
            [
                {
                    "sample_id": "bad-1",
                    "conversation": {
                        "session_1": [{"dia_id": "D1:1", "speaker": "A"}],
                        "session_3": [{"dia_id": "D3:1", "speaker": "A"}],
                        "session_4": [{"dia_id": "D4:1", "speaker": "A"}],
                    },
                }
            ]
            * 10
        ),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="must be contiguous"):
        build_manifest(raw_path)
