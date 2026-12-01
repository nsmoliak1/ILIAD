"""Card parsing from LLM replies, and significant-figure rounding."""

import json

from iliad.llm import cards
from iliad.rounding import round_record, round_sf, round_sf_or_int


def test_cards_are_recovered_from_prose_and_fences():
    reply = (
        "Here are the cards.\n```ndjson\n"
        '{"hypothesis_id": "A", "hypothesis_note": "n", "descriptors": ["MolLogP"]}\n'
        "```\nAnd one pretty-printed:\n"
        '{\n  "hypothesis_id": "B",\n  "hypothesis_note": "m",\n  "descriptors": ["TPSA"]\n}\n'
        '{"not": "a card"}'
    )
    rows = cards.parse_rows(reply)
    assert [json.loads(r)["hypothesis_id"] for r in rows] == ["A", "B"]


def test_repeated_id_keeps_the_last_copy():
    reply = (
        '{"hypothesis_id": "A", "hypothesis_note": "first", "descriptors": []}'
        '{"hypothesis_id": "A", "hypothesis_note": "second", "descriptors": []}'
    )
    rows = cards.parse_rows(reply)
    assert len(rows) == 1 and json.loads(rows[0])["hypothesis_note"] == "second"


def test_ids_are_folder_safe_and_capped_deterministically():
    long_id = "X" * 60
    assert len(cards.safe_id(long_id)) <= cards.MAX_ID_LENGTH
    assert cards.safe_id(long_id) == cards.safe_id(long_id)
    assert cards.safe_id("short") == "short"
    assert cards.safe_id("a/b:c") == "a_b_c"
    assert cards.safe_id("..") == "card_.."


def test_round_sf():
    assert round_sf(123456.0) == 123000.0
    assert round_sf(0.00012345) == 0.000123
    assert round_sf(float("nan")) is None
    assert round_sf_or_int(1234.0, integral=True) == 1234
    assert round_record({"a": [1.23456, 2], "b": "x"}) == {"a": [1.23, 2], "b": "x"}
