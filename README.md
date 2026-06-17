# Loan Amortization Calculator

[![tests](https://github.com/ayondey47/loan-amortization-calculator/actions/workflows/tests.yml/badge.svg)](https://github.com/ayondey47/loan-amortization-calculator/actions/workflows/tests.yml)

A dependency-free calculator that builds a full month-by-month **amortization
schedule** for any installment loan (mortgage, auto, personal) and models the
payoff impact of a fixed **extra monthly principal payment** — how many months
it removes from the term and how much interest it saves over the life of the
loan.

## Install

Python 3.10+ standard library only.

```bash
git clone https://github.com/ayondey47/loan-amortization-calculator.git
cd loan-amortization-calculator
```

## Usage

```bash
# $250,000 at 6.5% APR over 360 months
python cli.py 250000 6.5 360

# Add $200/month extra and export the schedule
python cli.py 250000 6.5 360 --extra 200 --csv schedule.csv --rows 3
```

```
$ python cli.py 250000 6.5 360 --extra 200
Monthly payment: $1,580.17
Payoff time:     265 months (22y 1m)
Total interest:  $221,243.10
Total paid:      $471,243.10
Interest saved:  $97,618.12 (vs. no extra payment)
```

That one example captures the point of the tool: $200 extra a month on this loan
pays it off almost 8 years early and saves nearly $98k in interest.

### Options

| Flag        | Meaning                                        |
|-------------|------------------------------------------------|
| `--extra N` | Extra principal paid every month               |
| `--csv P`   | Write the full schedule to CSV at path `P`      |
| `--rows N`  | Print the first `N` rows of the schedule        |

## Library use

```python
from amortize import monthly_payment, build_schedule

monthly_payment(200_000, 0.06, 360)        # 1199.10

result = build_schedule(200_000, 0.06, 360, extra_payment=200)
result.payoff_months     # months until paid off
result.total_interest    # total interest paid
result.interest_saved    # vs. the no-extra baseline
result.rows              # list[ScheduleRow]
```

Note the API takes the rate as a **decimal** (`0.06`); the CLI takes **percent**
(`6.0`) for convenience.

## Tests

```bash
python -m pytest
```

11 tests validate the payment formula against a known $200k/6%/30yr mortgage
(~$1,199.10/mo, ~$231,676 total interest), the zero-interest edge case, payoff
to a zero balance, and the extra-payment savings logic.

## License

MIT — see [LICENSE](LICENSE).
