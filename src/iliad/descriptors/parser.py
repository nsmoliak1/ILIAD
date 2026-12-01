"""Parser for the descriptor expression language used in cards.

Grammar: registered names, numeric literals, `+ - * /` (operators must be surrounded by spaces),
parentheses, unary transforms `ln1p abs indicator mass_weighted per_heavy_atom per_ring per_volume tanh
sqrt`, and `max(a, b)`, `min(a, b)`, `ifelse(condition, a, b)`. Comparisons (`> < >= <= == !=`) are
allowed only as the condition of `ifelse` and as the argument of `indicator`. Shorthand forms
`transform:name`, an unspaced `a/b`, and named composite aliases are accepted where a name does not resolve.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from iliad.descriptors import registry
from iliad.descriptors.registry import UnknownDescriptorError

TRANSFORMS: frozenset[str] = frozenset({
    "ln1p", "abs", "indicator", "mass_weighted", "per_heavy_atom", "per_ring", "per_volume", "tanh", "sqrt",
})
_FUNCTION_ARITY: dict[str, int] = {"max": 2, "min": 2, "ifelse": 3}
_COMPARISONS: frozenset[str] = frozenset({">", "<", ">=", "<=", "==", "!="})
_NUMERIC_LITERAL = re.compile(r"^-?\d+(\.\d+)?([eE][+-]?\d+)?$")

NAMED_COMPOSITES: dict[str, str] = {
    "logp_polar_balance": "MolLogP / TPSA",
    "polar_surface_fraction": "TPSA / LabuteASA",
    "donor_acceptor_balance": "NumHDonors / NumHAcceptors",
    "estate_polarisation": "MinEStateIndex / MaxEStateIndex",
    "charge_span": "MaxPartialCharge - MinPartialCharge",
    "charged_surface_fraction": "PEOE_VSA12 / LabuteASA",
    "base_density": "nBase / HeavyAtomCount",
    "acid_density": "nAcid / HeavyAtomCount",
    "heteroatom_composition": "nN / max(nN + nO, 1)",
}


@dataclass(frozen=True)
class Node:
    """One parsed expression node. `source` is the text the node was parsed from."""

    name: str
    source: str
    backend: str | None = None
    value: float | None = None
    transform: str | None = None
    op: str | None = None
    left: Node | None = None
    right: Node | None = None
    function: str | None = None
    args: tuple[Node, ...] | None = None
    comparison: str | None = None

    @property
    def column(self) -> str:
        """Column name of this expression in a descriptor matrix."""
        return self.source or self.name


def parse(expression: str) -> Node:
    """Parse one descriptor expression; raises UnknownDescriptorError or ValueError."""
    parser = _Parser(expression)
    node = parser.expression()
    parser.finish()
    return node


def parse_card(descriptors: list[str]) -> tuple[list[Node], list[str]]:
    """Parse a card's descriptor list; returns (parsed nodes, entries that did not parse)."""
    nodes: list[Node] = []
    rejected: list[str] = []
    for raw in descriptors:
        if not isinstance(raw, str):
            raise ValueError(f"Descriptor entries must be strings, got {raw!r}")
        try:
            nodes.append(parse(raw))
        except UnknownDescriptorError as exc:
            rejected.append(str(exc))
        except ValueError:
            rejected.append(raw)
    return nodes, rejected


def _shorthand(token: str, source: str) -> Node | None:
    """Parse `transform:name`, unspaced `a/b` and named composites; None when the token is none of these."""
    if token in NAMED_COMPOSITES:
        return parse(NAMED_COMPOSITES[token])
    if ":" in token:
        transform, rhs = token.split(":", 1)
        if transform in TRANSFORMS and rhs:
            target = parse(rhs)
            return Node(name=f"{transform}({target.name})", source=source, transform=transform, left=target)
    slash = _top_level_index(token, "/")
    if slash is not None:
        lhs, rhs = token[:slash].strip(), token[slash + 1:].strip()
        if lhs and rhs:
            left, right = parse(lhs), parse(rhs)
            return Node(name=f"({left.name} / {right.name})", source=source, op="/", left=left, right=right)
    return None


def _top_level_index(token: str, char: str) -> int | None:
    depth = 0
    for index, c in enumerate(token):
        if c == "(":
            depth += 1
        elif c == ")":
            depth = max(0, depth - 1)
        elif c == char and depth == 0:
            return index
    return None


class _Parser:
    """Recursive-descent parser over the token list."""

    def __init__(self, text: str) -> None:
        self.source = text.strip()
        self.tokens = _tokenise(self.source)
        self.index = 0

    def expression(self) -> Node:
        node = self.term()
        while self._peek() in {"+", "-"}:
            op = self._next()
            rhs = self.term()
            node = Node(name=f"({node.name} {op} {rhs.name})", source=self.source, op=op, left=node, right=rhs)
        return node

    def term(self) -> Node:
        node = self.factor()
        while self._peek() in {"*", "/"}:
            op = self._next()
            rhs = self.factor()
            node = Node(name=f"({node.name} {op} {rhs.name})", source=self.source, op=op, left=node, right=rhs)
        return node

    def factor(self) -> Node:
        token = self._peek()
        if token is None:
            raise ValueError(f"Unexpected end of expression: {self.source}")
        if token == "(":
            self._next()
            node = self.expression()
            self._expect(")")
            return node
        if _NUMERIC_LITERAL.match(token):
            self._next()
            return Node(name=token, source=self.source, value=float(token))
        if token in _FUNCTION_ARITY and self._peek(1) == "(":
            return self.function()
        if token in TRANSFORMS and self._peek(1) == "(":
            transform = self._next()
            self._expect("(")
            target = self.expression_or_condition() if transform == "indicator" else self.expression()
            self._expect(")")
            return Node(name=f"{transform}({target.name})", source=self.source, transform=transform, left=target)
        name = self._next()
        try:
            backend = registry.backend(name)
        except UnknownDescriptorError:
            shorthand = _shorthand(name, self.source)
            if shorthand is not None:
                return shorthand
            raise
        return Node(name=name, source=self.source, backend=backend)

    def function(self) -> Node:
        function = self._next()
        self._expect("(")
        if function == "ifelse":
            args = [self.condition()]
            self._expect(",")
            args.append(self.expression())
            self._expect(",")
            args.append(self.expression())
        else:
            args = []
            for i in range(_FUNCTION_ARITY[function]):
                if i:
                    self._expect(",")
                args.append(self.expression())
        self._expect(")")
        return Node(
            name=f"{function}({', '.join(a.name for a in args)})", source=self.source,
            function=function, args=tuple(args),
        )

    def expression_or_condition(self) -> Node:
        left = self.expression()
        op = self._peek()
        if op not in _COMPARISONS:
            return left
        self._next()
        right = self.expression()
        return Node(name=f"({left.name} {op} {right.name})", source=self.source, comparison=op, left=left, right=right)

    def condition(self) -> Node:
        node = self.expression_or_condition()
        if node.comparison is None:
            raise ValueError(f"Expected a comparison in ifelse condition, got '{self._peek()}': {self.source}")
        return node

    def finish(self) -> None:
        if self.index != len(self.tokens):
            raise ValueError(f"Unexpected trailing token '{self.tokens[self.index]}' in: {self.source}")

    def _peek(self, offset: int = 0) -> str | None:
        target = self.index + offset
        return self.tokens[target] if 0 <= target < len(self.tokens) else None

    def _next(self) -> str:
        token = self._peek()
        if token is None:
            raise ValueError(f"Unexpected end of expression: {self.source}")
        self.index += 1
        return token

    def _expect(self, token: str) -> None:
        got = self._next()
        if got != token:
            raise ValueError(f"Expected '{token}' but got '{got}' in: {self.source}")


def _tokenise(text: str) -> list[str]:
    """Split into tokens; arithmetic and comparison operators count only when surrounded by spaces."""
    tokens: list[str] = []
    current: list[str] = []

    def flush() -> None:
        if current:
            tokens.append("".join(current))
            current.clear()

    length = len(text)
    i = 0
    while i < length:
        char = text[i]
        if char.isspace():
            flush()
            i += 1
            continue
        if char in "(),":
            flush()
            tokens.append(char)
            i += 1
            continue
        if char in "><=!":
            prev_char = text[i - 1] if i > 0 else " "
            next_char = text[i + 1] if i + 1 < length else " "
            after_eq = text[i + 2] if i + 2 < length else " "
            if next_char == "=" and prev_char.isspace() and after_eq.isspace():
                flush()
                tokens.append(char + "=")
                i += 2
                continue
            if char in "><" and prev_char.isspace() and next_char.isspace():
                flush()
                tokens.append(char)
                i += 1
                continue
        # A signed literal after "(", "," or a comparison: `max(MolWt, -1)` keeps "-1" whole.
        if char == "-" and i + 1 < length and text[i + 1].isdigit():
            last = tokens[-1] if tokens else None
            if last in {"(", ",", *_COMPARISONS}:
                current.append(char)
                i += 1
                continue
        if char in "+-*/":
            prev_char = text[i - 1] if i > 0 else " "
            next_char = text[i + 1] if i + 1 < length else " "
            if prev_char.isspace() and next_char.isspace():
                flush()
                tokens.append(char)
                i += 1
                continue
        current.append(char)
        i += 1
    flush()
    return tokens
