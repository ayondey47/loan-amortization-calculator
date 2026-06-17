"""Loan amortization schedules and extra-payment payoff analysis."""

from .schedule import (
    monthly_payment,
    build_schedule,
    AmortizationResult,
    ScheduleRow,
)

__all__ = [
    "monthly_payment",
    "build_schedule",
    "AmortizationResult",
    "ScheduleRow",
]
__version__ = "1.0.0"
