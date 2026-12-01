"""Descriptor expression parsing."""

import pytest

from iliad.descriptors import parser
from iliad.descriptors.registry import UnknownDescriptorError


def test_base_name_is_its_own_column():
    node = parser.parse("MolLogP")
    assert node.backend == "rdkit" and node.column == "MolLogP"


def test_operators_need_surrounding_spaces():
    assert parser.parse("MolLogP / TPSA").op == "/"
    assert parser.parse("MolLogP/TPSA").op == "/"
    assert parser.parse("MolLogP / TPSA").column == "MolLogP / TPSA"


def test_named_composite_takes_its_expansion_as_column():
    assert parser.parse("logp_polar_balance").column == "MolLogP / TPSA"


def test_transform_shorthand():
    node = parser.parse("ln1p:TPSA")
    assert node.transform == "ln1p" and node.column == "ln1p:TPSA"


def test_indicator_accepts_a_comparison_and_ifelse_requires_one():
    assert parser.parse("indicator(MolLogP > 3)").left.comparison == ">"
    assert parser.parse("ifelse(MolLogP > 3, TPSA, 0)").function == "ifelse"
    with pytest.raises(ValueError):
        parser.parse("ifelse(MolLogP, TPSA, 0)")


def test_negative_literal_after_comma():
    node = parser.parse("max(MolLogP, -1)")
    assert node.args[1].value == -1.0


def test_unknown_name_is_reported_not_raised_by_parse_card():
    nodes, rejected = parser.parse_card(["MolLogP", "NotADescriptor", "MolLogP +"])
    assert [n.column for n in nodes] == ["MolLogP"]
    assert rejected == ["NotADescriptor", "MolLogP +"]


def test_unknown_name_raises():
    with pytest.raises(UnknownDescriptorError):
        parser.parse("NotADescriptor")
