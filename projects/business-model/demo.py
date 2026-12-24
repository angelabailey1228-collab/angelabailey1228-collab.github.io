"""虚构展陈服务商的单年资金缺口测算，所有金额都是模拟单位。"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Line:
    price: int
    unit_cost: int
    monthly_units: tuple


def project(lines, fixed_cost, collection_lag, opening_cash):
    """每月末收回到期账款。只看当年，超出末月的款项作为应收列示。"""
    if not isinstance(collection_lag, int) or collection_lag < 0:
        raise ValueError("账期须为非负整数月")
    if not lines or min(fixed_cost, opening_cash) < 0:
        raise ValueError("请检查业务线、固定支出和期初现金")
    for line in lines:
        if len(line.monthly_units) != 12 or min(line.price, line.unit_cost, *line.monthly_units) < 0:
            raise ValueError("每条业务线需有 12 个月的非负销量和非负单价、单位成本")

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
        Line(80, 42, (12, 16, 20, 25, 30, 36, 40, 45, 50, 55, 60, 65)),  # 展台搭建
        Line(12, 7, (40, 52, 60, 72, 75, 84, 90, 98, 108, 110, 115, 125)),  # 展示架销售
    ]
    print("虚构展陈业务 | 金额为模拟单位")
    for delay in (0, 1, 3):
        surplus, need, month, receivables = project(lines, 900, delay, 600)
        peak = f"{month} 月" if month else "无缺口"
        print(f"账期 {delay} 月  经营结余 {surplus:,}  最大缺口 {need:,}  "
              f"缺口峰值 {peak}  年末应收 {receivables:,}")


if __name__ == "__main__":
    main()
