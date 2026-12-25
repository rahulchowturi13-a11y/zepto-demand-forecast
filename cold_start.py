"""Part E3: forecast, reality check and intervals for the SKUs with too little history."""
import math

import pandas as pd

from forecast import HORIZON, MIN_WEEKS, ORIGIN, WINDOW, festive_multipliers, load_weekly, load_weeks


def cold_start_stats(weekly):
    """Return n, mean and sample SD of non-festive weeks for SKUs below the R2 minimum."""
    window = weekly[weekly["week_no"].between(ORIGIN + 1 - WINDOW, ORIGIN) & (weekly["is_festive_week"] == 0)]
    stats = window.groupby(["sku_id", "category"]).agg(
        n_weeks=("weekly_units", "size"), baseline_units=("weekly_units", "mean"),
        sd=("weekly_units", "std"), price_inr=("price_inr", "last")).reset_index()
    return stats[stats["n_weeks"] < MIN_WEEKS]


def main():
    """Save the cold-start forecast and print the checks."""
    weekly = load_weekly()
    stats = cold_start_stats(weekly)
    mult = festive_multipliers(ORIGIN, weekly)
    weeks = load_weeks()
    weeks = weeks[weeks["week_no"].between(ORIGIN + 1, ORIGIN + HORIZON)]
    fc = stats.merge(weeks, how="cross")
    fc["multiplier"] = [1.0 if f == "" else mult[(c, f)] for c, f in zip(fc["category"], fc["festival_label"])]
    fc["forecast_units"] = fc["baseline_units"] * fc["multiplier"]
    fc["value_inr"] = fc["forecast_units"] * fc["price_inr"]
    fc[["sku_id", "week_no", "festival_label", "n_weeks", "baseline_units", "multiplier",
        "forecast_units", "price_inr", "value_inr"]].to_csv("outputs/forecast_cold_start.csv", index=False)
    print(len(fc), "rows saved; total", f"{fc.forecast_units.sum():,.0f} units, INR {fc.value_inr.sum():,.0f}")
    print(fc.groupby("sku_id")[["forecast_units", "value_inr"]].sum().round(0).to_string())

    check = weekly[weekly["week_no"].isin([143, 144])].merge(stats[["sku_id", "baseline_units"]], on="sku_id")
    check["predicted"] = [b * mult[(c, "Navratri")] for b, c in zip(check["baseline_units"], check["category"])]
    check["ape"] = (check["weekly_units"] - check["predicted"]).abs() / check["weekly_units"] * 100
    print("Navratri check\n", check[["sku_id", "week_no", "weekly_units", "predicted", "ape"]].round(1).to_string(index=False))
    print(f"mean ape {check['ape'].mean():.1f}%")

    half = 1.96 * stats["sd"] / stats["n_weeks"].map(math.sqrt)
    print("Intervals\n", stats.assign(half=half, low=stats.baseline_units - half, high=stats.baseline_units + half)
          [["sku_id", "n_weeks", "baseline_units", "sd", "half", "low", "high"]].round(1).to_string(index=False))


if __name__ == "__main__":
    main()
