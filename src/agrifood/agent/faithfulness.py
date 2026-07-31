"""Post-generation faithfulness check: memo fidelity as a measurable number.

Every numeric token in the generated memo text is checked against the set of
"known values" - every number that actually came out of a Calculator call
during that session (recursively collected from the data pack, including
numbers embedded in citation-tag strings like year ranges). This is how
"memo fidelity" (a brief-required metric) becomes a checkable score instead
of an assertion.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

_NUMBER_RE = re.compile(r"-?\d[\d,]*\.?\d*")


@dataclass
class FaithfulnessReport:
    total_numbers: int
    cited_numbers: int
    untraceable: list[str] = field(default_factory=list)

    @property
    def fidelity_score(self) -> float:
        if self.total_numbers == 0:
            return 1.0
        return self.cited_numbers / self.total_numbers


def _parse_number(token: str) -> float | None:
    cleaned = token.replace(",", "")
    try:
        return float(cleaned)
    except ValueError:
        return None


def _walk(obj) -> list[float]:
    values: list[float] = []
    if isinstance(obj, dict):
        for v in obj.values():
            values.extend(_walk(v))
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            values.extend(_walk(v))
    elif isinstance(obj, bool):
        pass
    elif isinstance(obj, (int, float)):
        values.append(float(obj))
    elif isinstance(obj, str):
        for m in _NUMBER_RE.finditer(obj):
            parsed = _parse_number(m.group())
            if parsed is not None:
                values.append(parsed)
    return values


def collect_known_values(data_pack: dict) -> list[float]:
    """Recursively collects every numeric value (and numbers embedded in
    strings, e.g. year ranges inside citation tags) from a Calculator data pack."""
    return _walk(data_pack)


def check_faithfulness(memo_text: str, known_values: list[float], tolerance: float = 0.5) -> FaithfulnessReport:
    total = 0
    cited = 0
    untraceable: list[str] = []
    for tok in _NUMBER_RE.findall(memo_text):
        val = _parse_number(tok)
        if val is None:
            continue
        total += 1
        if any(abs(val - kv) <= tolerance for kv in known_values):
            cited += 1
        else:
            untraceable.append(tok)
    return FaithfulnessReport(total_numbers=total, cited_numbers=cited, untraceable=untraceable)
