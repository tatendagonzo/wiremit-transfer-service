
"""Financial calculations for USD transfers."""

from decimal import Decimal, ROUND_HALF_UP


FEE_RATE = Decimal("0.03")
MINIMUM_FEE = Decimal("2.00")
MONEY_PRECISION = Decimal("0.01")


def calculate_fee(amount: Decimal) -> Decimal:
    """Calculate a 3% transfer fee with a minimum of USD 2."""

    percentage_fee = amount * FEE_RATE
    fee = max(percentage_fee, MINIMUM_FEE)

    return fee.quantize(
        MONEY_PRECISION,
        rounding=ROUND_HALF_UP,
    )
