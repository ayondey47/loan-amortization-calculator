"""Amortization math — pure functions, no I/O.

Computes the standard fixed-payment amortization schedule for an installment
loan (mortgage, auto, personal) and models the effect of an additional fixed
monthly principal payment: how many months it shaves off the term and how much
interest it saves over the life of the loan.
"""

from __future__ import annotations

from dataclasses import dataclass


def monthly_payment(principal: float, annual_rate: float, term_months: int) -> float:
    """Return the level monthly payment for a fully amortizing loan.

    ``annual_rate`` is the nominal APR as a decimal (e.g. 0.065 for 6.5%).
    """
    if principal <= 0:
        raise ValueError("principal must be positive")
    if term_months <= 0:
        raise ValueError("term_months must be positive")

    monthly_rate = annual_rate / 12
    if monthly_rate == 0:
        return principal / term_months
    factor = (1 + monthly_rate) ** term_months
    return principal * monthly_rate * factor / (factor - 1)


@dataclass
class ScheduleRow:
    """One month of an amortization schedule."""

    month: int
    payment: float
    principal: float
    interest: float
    balance: float


@dataclass
class AmortizationResult:
    """A full amortization schedule plus headline figures."""

    rows: list[ScheduleRow]
    monthly_payment: float
    total_interest: float
    total_paid: float
    payoff_months: int
    interest_saved: float  # vs. the no-extra-payment baseline (0 if none)

    def summary(self) -> str:
        years, months = divmod(self.payoff_months, 12)
        term = f"{years}y {months}m" if years else f"{months}m"
        lines = [
            f"Monthly payment: ${self.monthly_payment:,.2f}",
            f"Payoff time:     {self.payoff_months} months ({term})",
            f"Total interest:  ${self.total_interest:,.2f}",
            f"Total paid:      ${self.total_paid:,.2f}",
        ]
        if self.interest_saved > 0:
            lines.append(f"Interest saved:  ${self.interest_saved:,.2f} (vs. no extra payment)")
        return "\n".join(lines)


def _total_interest_no_extra(principal, annual_rate, term_months, payment) -> float:
    """Interest paid over the scheduled term with no extra payments."""
    balance = principal
    monthly_rate = annual_rate / 12
    total = 0.0
    for _ in range(term_months):
        interest = balance * monthly_rate
        principal_paid = payment - interest
        balance -= principal_paid
        total += interest
        if balance <= 0:
            break
    return total


def build_schedule(
    principal: float,
    annual_rate: float,
    term_months: int,
    extra_payment: float = 0.0,
) -> AmortizationResult:
    """Build the month-by-month schedule, optionally with a fixed extra payment.

    The extra payment is applied to principal every month; the loan is paid off
    as soon as the balance reaches zero, which may be before ``term_months``.
    """
    if extra_payment < 0:
        raise ValueError("extra_payment cannot be negative")

    base_payment = monthly_payment(principal, annual_rate, term_months)
    monthly_rate = annual_rate / 12

    rows: list[ScheduleRow] = []
    balance = principal
    total_interest = 0.0
    total_paid = 0.0
    month = 0

    # Guard against a pathological non-amortizing case (extra=0 and payment
    # barely covers interest). With a positive extra payment this always ends.
    max_months = term_months + 1
    while balance > 0 and month < max_months:
        month += 1
        interest = balance * monthly_rate
        scheduled_principal = base_payment - interest
        principal_component = scheduled_principal + extra_payment
        # Final payment: never pay more than the outstanding balance.
        if principal_component >= balance:
            principal_component = balance
            payment = balance + interest
        else:
            payment = base_payment + extra_payment
        balance -= principal_component
        total_interest += interest
        total_paid += payment
        rows.append(ScheduleRow(
            month=month,
            payment=round(payment, 2),
            principal=round(principal_component, 2),
            interest=round(interest, 2),
            balance=round(max(balance, 0.0), 2),
        ))

    interest_saved = 0.0
    if extra_payment > 0:
        baseline = _total_interest_no_extra(
            principal, annual_rate, term_months, base_payment
        )
        interest_saved = baseline - total_interest

    return AmortizationResult(
        rows=rows,
        monthly_payment=round(base_payment, 2),
        total_interest=round(total_interest, 2),
        total_paid=round(total_paid, 2),
        payoff_months=month,
        interest_saved=round(interest_saved, 2),
    )
