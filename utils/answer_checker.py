"""Answer validation helpers for numeric and text physics problems."""

import math
import re

_NUMERIC_PATTERN = re.compile(
    r"^\s*([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)\s*(.*?)\s*$"
)


def _normalize_unit(unit: str) -> str:
    """Normalize a physical unit string for comparison."""
    return re.sub(r"\s+", "", unit.strip()).casefold()


def parse_numeric_input(given: str, expected_unit: str = "") -> float | None:
    """Parse a user numeric answer, accepting comma decimals and an optional unit.

    Examples accepted for expected_unit='m':
    - '2,5' -> 2.5
    - '2.50 m' -> 2.5
    - ' 2,50m ' -> 2.5
    Rejected:
    - 'abc' -> None
    - '2.50 kg' (when expected_unit='m') -> None
    """
    if not given or not isinstance(given, str):
        return None

    normalized = given.strip().replace(",", ".")
    match = _NUMERIC_PATTERN.match(normalized)
    if not match:
        return None

    num_str, trailing = match.groups()
    if trailing:
        norm_trailing = _normalize_unit(trailing)
        if expected_unit:
            if norm_trailing != _normalize_unit(expected_unit):
                return None
        else:
            # Without an expected unit, reject unexpected non-unit words.
            return None

    try:
        value = float(num_str)
    except ValueError:
        return None

    if not math.isfinite(value):
        return None
    return value


def check_numeric_answer(
    given: str,
    expected: str,
    tolerance: float = 0.01,
    unit: str = "",
) -> tuple[bool, float | None]:
    """Check a numeric answer within relative tolerance.

    Returns (is_correct, parsed_value).
    """
    parsed_given = parse_numeric_input(given, expected_unit=unit)
    if parsed_given is None:
        return False, None

    expected_clean = expected.strip().replace(",", ".")
    try:
        expected_val = float(expected_clean)
    except ValueError:
        return False, parsed_given

    if not math.isfinite(expected_val):
        return False, parsed_given

    tol = max(0.0, float(tolerance))
    if expected_val == 0:
        is_correct = abs(parsed_given) <= tol + 1e-12
    else:
        relative_error = abs(parsed_given - expected_val) / abs(expected_val)
        is_correct = relative_error <= tol + 1e-12

    return is_correct, parsed_given


def check_text_answer(given: str, expected: str) -> bool:
    """Check a text answer using case-insensitive trimmed comparison."""
    norm_given = " ".join(given.strip().casefold().split())
    norm_expected = " ".join(expected.strip().casefold().split())
    return bool(norm_given) and norm_given == norm_expected
