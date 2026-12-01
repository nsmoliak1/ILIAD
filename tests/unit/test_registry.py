"""The descriptor registry holds exactly the names the descriptor reference defines."""

import re

from iliad.descriptors import parser, registry
from iliad.descriptors.backends import rdkit
from iliad.prompt.render import DESCRIPTOR_REFERENCE

_FAMILIES = (
    re.compile(r"^(SlogP_VSA|SMR_VSA|PEOE_VSA|EState_VSA|VSA_EState)\d+$"),
    re.compile(r"^ErG_"),
    re.compile(r"^n\d*[A-Za-z]*Ring$"),
)


def test_every_registered_name_is_defined_by_the_reference():
    tokens = set(re.findall(r"[A-Za-z_][A-Za-z0-9_\-]*", DESCRIPTOR_REFERENCE.read_text(encoding="utf-8")))
    undefined = [n for n in registry.names() if n not in tokens and not any(f.match(n) for f in _FAMILIES)]
    assert undefined == []


def test_registry_size():
    assert len(registry.names()) == 568


def test_named_composites_and_fragments_resolve():
    for expansion in parser.NAMED_COMPOSITES.values():
        parser.parse(expansion)
    assert len(rdkit.FRAGMENT_NAMES) == 82
    for name in rdkit.FRAGMENT_NAMES:
        assert registry.backend(name) == "rdkit"


def test_erg_pairs_resolve_in_either_order():
    assert registry.backend("ErG_D_Ac_near") == registry.backend("ErG_Ac_D_near") == "erg"
