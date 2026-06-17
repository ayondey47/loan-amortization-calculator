"""Tests for amortization math against known financial values."""

import pytest

from amortize import build_schedule, monthly_payment


def test_monthly_payment_known_mortgage():
    # $200,000 at 6% APR over 30 years (360 months) -> ~$1,199.10/mo.
    pmt = monthly_payment(200_000, 0.06, 360)
    assert pmt == pytest.approx(1199.10, abs=0.01)


def test_zero_interest_is_principal_over_term():
    assert monthly_payment(12_000, 0.0, 12) == pytest.approx(1000.0)


def test_invalid_inputs_raise():
    with pytest.raises(ValueError):
        monthly_payment(0, 0.05, 360)
    with pytest.raises(ValueError):
        monthly_payment(1000, 0.05, 0)


def test_schedule_pays_off_to_zero():
    result = build_schedule(200_000, 0.06, 360)
    assert result.payoff_months == 360
    assert len(result.rows) == 360
    # Final balance is fully paid.
    assert result.rows[-1].balance == 0.0


def test_first_month_interest_is_correct():
    result = build_schedule(200_000, 0.06, 360)
    # First month interest = 200000 * 0.06/12 = 1000.00.
    assert result.rows[0].interest == pytest.approx(1000.0, abs=0.01)


def test_total_interest_reasonable():
    result = build_schedule(200_000, 0.06, 360)
    # Well-known figure: ~$231,676 total interest over the life of the loan.
    assert result.total_interest == pytest.approx(231_676, abs=50)


def test_total_paid_is_principal_plus_interest():
    result = build_schedule(200_000, 0.06, 360)
    assert result.total_paid == pytest.approx(200_000 + result.total_interest, abs=1.0)


def test_extra_payment_shortens_term_and_saves_interest():
    base = build_schedule(200_000, 0.06, 360)
    extra = build_schedule(200_000, 0.06, 360, extra_payment=200)
    assert extra.payoff_months < base.payoff_months
    assert extra.total_interest < base.total_interest
    assert extra.interest_saved == pytest.approx(
        base.total_interest - extra.total_interest, abs=1.0
    )


def test_extra_payment_balance_never_negative():
    result = build_schedule(50_000, 0.045, 120, extra_payment=500)
    assert all(row.balance >= 0 for row in result.rows)
    assert result.rows[-1].balance == 0.0


def test_negative_extra_raises():
    with pytest.raises(ValueError):
        build_schedule(1000, 0.05, 12, extra_payment=-10)


def test_summary_contains_key_lines():
    text = build_schedule(200_000, 0.06, 360, extra_payment=200).summary()
    assert "Monthly payment" in text
    assert "Interest saved" in text
