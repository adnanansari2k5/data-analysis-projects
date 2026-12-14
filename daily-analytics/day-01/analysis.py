"""Generate and analyse a fictional quick-commerce store. Python 3.10+."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent


def generate():
    rng = np.random.default_rng(42)
    n = 1200
    orders = pd.DataFrame({
        "order_id": np.arange(1, n + 1),
        "date": rng.choice(pd.date_range("2026-11-01", periods=30), n),
        "slot": rng.choice(["Morning", "Afternoon", "Evening"], n, p=[.3, .25, .45]),
        "basket_inr": rng.integers(100, 901, n)
    })
    risk = np.where(orders.slot == "Evening", .12, .05)
    orders["cancelled"] = rng.random(n) < risk
    return orders


def summarize(df):
    if df.isna().any().any() or not df.order_id.is_unique or (df.basket_inr < 0).any():
        raise ValueError("Check missing values, duplicate orders and negative prices")
    sales = df.basket_inr.where(~df.cancelled)
    result = df.assign(sales=sales).groupby("slot").agg(
        orders=("order_id", "size"), delivered=("sales", "count"),
        sales_inr=("sales", "sum"), avg_basket_inr=("sales", "mean"),
        cancelled_pct=("cancelled", "mean"))
    result.cancelled_pct *= 100
    return result.round(2).sort_values("sales_inr", ascending=False)


if __name__ == "__main__":
    data = generate()
    summary = summarize(data)
    data.to_csv(ROOT / "orders.csv", index=False)
    summary.to_csv(ROOT / "summary.csv")
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.3), layout="constrained")
    for ax, key, label, color in zip(axes, ["sales_inr", "cancelled_pct"],
            ["Delivered basket value (INR)", "Cancellation rate (%)"], ["#08776d", "#bc5126"]):
        bars = ax.barh(summary.index, summary[key], color=color, height=.55)
        ax.invert_yaxis()
        ax.bar_label(bars, labels=[f"{v:,.2f}" for v in summary[key]], padding=5)
        ax.set_title(label, loc="left")
        ax.set_xlim(0, summary[key].max() * 1.5)
        ax.set_xticks([])
        ax.spines[:].set_visible(False)
    fig.suptitle("November 2026   /   Simulated quick-commerce orders", weight="bold")
    plt.rcParams["svg.fonttype"] = "none"
    fig.savefig(ROOT / "slots.svg")
