# Descriptor reference: authoring rules

These rules apply to `descriptor_referenceV1.md`.

## 1. Entry

| Part | Rule |
|---|---|
| name | the exact, case-sensitive identifier that the registry resolves; one name per descriptor |
| interpretation | one line that states what the descriptor measures |
| formula or counting rule | the formula or counting rule that defines the descriptor replaces the interpretation; where a counting rule is ambiguous, a worked count follows it (butane 1, ethanol 0) |
| source | RDKit or Mordred descriptor: the line condenses the library's documentation into one common form. Descriptor computed in `descriptors/backends/formal_charge.py`, `fragment_extras.py`, `locus.py` or `erg.py`: the line is written from that code |

## 2. Sentences outside entries

A sentence outside an entry states one of these:

- a formula, counting rule or bound;
- a relation between descriptors (`TPSA_ring + TPSA_chain = TPSA`);
- the part of the input that a computation uses, or how it treats `NaN`;
- a form that composes descriptors.

## 3. Excluded

- a conclusion drawn from a descriptor value, about an endpoint or a model;
- a threshold for a decision;
- a role label that restates a definition.

## 4. Layout

1. Put the composition grammar first.
2. Give each descriptor family one section.
3. State each pattern family (`ErG_<pair>_<band>`) once in total, as the pattern plus its enumerated parts.
4. Define each notation before its first use.

## 5. Check

1. Run `tests/unit/test_registry.py`. It fails when a registered name is missing from the reference, except names of three pattern families: surface-area bins, ErG pairs and ring counts.
2. Compare each entry of a descriptor computed in the four files named in section 1 with its code.
