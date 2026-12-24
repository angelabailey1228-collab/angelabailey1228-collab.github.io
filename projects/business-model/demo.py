"""Project month-end cash needs for a fictional exhibition contractor."""

from calendar import month_name
from dataclasses import dataclass


@dataclass(frozen=True)
class Line:
    price: int
    unit_cost: int
    monthly_units: tuple[int, ...]


def project(lines, fixed_cost, collection_lag, opening_cash):
    """Track unpaid sales at year-end and the maximum month-end cash shortfall."""
    if not isinstance(collection_lag, int) or collection_lag < 0:
        raise ValueError("Collection lag must be a nonnegative number of whole months.")
    if not lines or min(fixed_cost, opening_cash) < 0:
        raise ValueError("Check the business lines, fixed costs, and opening cash.")
    for line in lines:
        if len(line.monthly_units) != 12 or min(line.price, line.unit_cost, *line.monthly_units) < 0:
            raise ValueError("Each line needs 12 monthly volumes and nonnegative inputs.")

    sales, costs, ending_cash = [], [], []
    cash = opening_cash
    for month in range(12):
        sales.append(sum(line.price * line.monthly_units[month] for line in lines))
        costs.append(fixed_cost + sum(line.unit_cost * line.monthly_units[month] for line in lines))
        receipts = sales[month - collection_lag] if month >= collection_lag else 0
        cash += receipts - costs[-1]
        ending_cash.append(cash)

    receivables = sum(sales[max(0, 12 - collection_lag):])
    surplus = sum(sales) - sum(costs)
    assert ending_cash[-1] + receivables == opening_cash + surplus
    need = max(0, -min(ending_cash))
    low_month = ending_cash.index(min(ending_cash)) + 1 if need else None
    return surplus, need, low_month, receivables


def main():
    lines = [
        Line(80, 42, (12, 16, 20, 25, 30, 36, 40, 45, 50, 55, 60, 65)),  # Installation
        Line(12, 7, (40, 52, 60, 72, 75, 84, 90, 98, 108, 110, 115, 125)),  # Rack sales
    ]
    print("Synthetic monetary units | lag in months")
    needs = {}
    for delay in (0, 1, 3):
        surplus, need, month, receivables = project(lines, 900, delay, 600)
        needs[delay] = need
        peak = month_name[month] if month else "None"
        print(f"lag {delay} | surplus {surplus:,} | peak shortfall {need:,} | "
              f"peak month {peak} | year-end receivables {receivables:,}")
    increase = needs[3] - needs[1]
    assert increase == 6207
    print(f"Additional peak shortfall from a two-month delay | {increase:,}")


if __name__ == "__main__":
    main()
