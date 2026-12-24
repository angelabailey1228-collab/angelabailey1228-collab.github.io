"""作品集独立示例。演示时间对齐和异常调用诊断，所有观测均为合成数据。"""

from datetime import date, timedelta
from random import Random
from statistics import fmean, pstdev


def by_day(records):
    """合并相同记录，拒绝同日不同值，避免静默覆盖。"""
    result = {}
    for day, value in records:
        if day in result and result[day] != value:
            raise ValueError(f"同日记录冲突 {day}")
        result[day] = value
    return result


def compare(values, window=20):
    """两个规则只比较共同可用日期。阈值仅用于这个通用传感器示例。"""
    if len(values) <= window or window < 2:
        raise ValueError("请至少提供两个历史观测和一个待测观测")
    relative, rolling = [], []
    for t in range(window, len(values)):
        x, prior = values[t], values[t - 1]
        past = values[t - window:t]
        scale = pstdev(past)
        # 接近零的分母可放大微小波动。零分母标记为不可计算。
        if prior == 0 or scale == 0:
            continue
        if abs(x - prior) / abs(prior) > 0.75:
            relative.append(t)
        if abs(x - fmean(past)) / scale > 2.5:
            rolling.append(t)
    return relative, rolling


def main():
    rng = Random(63)
    start = date(2025, 1, 1)
    days = [start + timedelta(days=i) for i in range(90)]
    sensors = []
    for j in range(4):
        rows = [(d, rng.uniform(-0.02, 0.02)) for i, d in enumerate(days) if i != j]
        sensors.append(by_day(rows + [rows[-1]]))
    common = sorted(set.intersection(*(set(s) for s in sensors)))
    values = [fmean(sensor[d] for sensor in sensors) for d in common]
    events = {30, 70}
    for i in events:
        values[i] += 0.4
    rel, roll = compare(values)
    assert len(common) == 86 and events <= set(roll)
    assert compare(values[:60])[1] == [i for i in roll if i < 60]
    assert len(roll) < len(rel)
    print(f"共同观测日 {len(common)}，预热 20 日，已知异常 {len(events)} 次")
    for name, indices in [("相对变化", rel), ("滚动标准化", roll)]:
        print(f"{name} | 触发 {len(indices)} 次 | 命中 {len(set(indices) & events)} 次"
              f" | 误报 {len(set(indices) - events)} 次")


if __name__ == "__main__":
    main()
