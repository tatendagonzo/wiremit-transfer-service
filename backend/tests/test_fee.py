
"""Unit tests for transfer fee calculations."""

from decimal import Decimal

import pytest

from app.fee import calculate_fee


@pytest.mark.parametrize(
    ("amount", "expected_fee"),
    [
        ("10.00", "2.00"),
        ("50.00", "2.00"),
        ("66.67", "2.00"),
        ("100.00", "3.00"),
        ("1000.00", "30.00"),
    ],
)
def test_required_fee_cases(amount, expected_fee):
    """Verify all five fee cases specified in the brief."""

    result = calculate_fee(Decimal(amount))

    assert result == Decimal(expected_fee)


def test_fee_rounds_half_up():
    """Verify that half-cent fees round up."""

    result = calculate_fee(Decimal("100.50"))

    assert result == Decimal("3.02")


def test_fee_above_minimum_threshold():
    """Verify the fee increases above the minimum."""

    result = calculate_fee(Decimal("67.00"))

    assert result == Decimal("2.01")


def test_fee_returns_decimal_with_two_places():
    """Verify the result retains monetary precision."""

    result = calculate_fee(Decimal("100.00"))

    assert isinstance(result, Decimal)
    assert result.as_tuple().exponent == -2
