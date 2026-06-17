"""Command-line interface for the loan amortization calculator.

Usage:
    python cli.py 250000 6.5 360
    python cli.py 250000 6.5 360 --extra 200 --csv schedule.csv
"""

from __future__ import annotations

import argparse
import csv

from amortize import build_schedule


def _write_csv(path: str, result) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["month", "payment", "principal", "interest", "balance"])
        for row in result.rows:
            writer.writerow([row.month, row.payment, row.principal,
                             row.interest, row.balance])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build a loan amortization schedule and payoff summary."
    )
    parser.add_argument("principal", type=float, help="Loan principal, e.g. 250000")
    parser.add_argument("apr", type=float, help="Annual rate in percent, e.g. 6.5")
    parser.add_argument("term_months", type=int, help="Term in months, e.g. 360")
    parser.add_argument("--extra", type=float, default=0.0,
                        help="Extra principal paid each month")
    parser.add_argument("--csv", help="Write the full schedule to this CSV path")
    parser.add_argument("--rows", type=int, default=0,
                        help="Print the first N schedule rows (0 = none)")
    args = parser.parse_args(argv)

    result = build_schedule(
        args.principal, args.apr / 100, args.term_months, args.extra
    )

    print(result.summary())

    if args.rows:
        print("\nmonth  payment    principal  interest   balance")
        for row in result.rows[: args.rows]:
            print(f"{row.month:5d}  {row.payment:9,.2f}  {row.principal:9,.2f}  "
                  f"{row.interest:9,.2f}  {row.balance:11,.2f}")

    if args.csv:
        _write_csv(args.csv, result)
        print(f"\nSchedule written to {args.csv} ({len(result.rows)} rows)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
