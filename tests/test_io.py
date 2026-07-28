import json

import pytest

from externalized_memory_bench.io import (
    canonical_json,
    load_jsonl,
    sha256_text,
    write_jsonl,
)


def test_jsonl_round_trip(tmp_path):
    path = tmp_path / "nested" / "rows.jsonl"
    rows = [{"id": "C3-01", "text": "记忆"}, {"id": "C3-02", "value": 2}]

    write_jsonl(path, rows)

    assert load_jsonl(path) == rows


def test_jsonl_rejects_non_object(tmp_path):
    path = tmp_path / "bad.jsonl"
    path.write_text(json.dumps(["not", "an", "object"]), encoding="utf-8")

    with pytest.raises(ValueError, match="not a JSON object"):
        load_jsonl(path)


def test_canonical_json_is_order_independent():
    assert canonical_json({"b": 2, "a": 1}) == canonical_json({"a": 1, "b": 2})


def test_sha256_text_is_stable():
    assert sha256_text("memory") == (
        "c064fbca9d9de8dd9bb0624984403b28d0da807a69365d4f7fb09123ecb0c405"
    )
