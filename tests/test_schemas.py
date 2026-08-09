import json
from pathlib import Path


SCHEMA_DIR = Path("schemas")


def test_representation_schemas_are_valid_and_locked():
    expected = {
        "m1_witness_trace.schema.json": ("M1", "m1_witness_trace_v1", "memories"),
        "m2_stable_profile.schema.json": ("M2", "m2_stable_profile_v1", "profile_statements"),
        "m3_temporal_profile.schema.json": ("M3", "m3_temporal_profile_v1", "claims"),
    }
    for filename, (condition, version, collection) in expected.items():
        schema = json.loads((SCHEMA_DIR / filename).read_text(encoding="utf-8"))
        assert schema["type"] == "object"
        assert schema["additionalProperties"] is False
        assert schema["properties"]["condition"]["const"] == condition
        assert schema["properties"]["representation_version"]["const"] == version
        assert collection in schema["properties"]
