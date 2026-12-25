"""Part B: festive-uplift forecast (definitions R2 to R5 of the brief)."""
import pandas as pd

ORIGIN = 144
HORIZON = 4
WINDOW = 12
MIN_WEEKS = 4
OUT_FILE = "outputs/forecast_next4w.csv"


def load_weekly():
    """Return weekly demand with the category of each SKU."""
    weekly = pd.read_csv("data/weekly_demand.csv")
    return weekly.merge(pd.read_csv("data/sku_master.csv")[["sku_id", "category"]], on="sku_id")


def load_weeks():
    """Return one row per calendar week with its start date and festival label."""
    cal = pd.read_csv("data/calendar.csv", keep_default_na=False)
    return cal[["week_no", "week_start", "festival_label"]].drop_duplicates()


def baseline(weekly, week):
    """R2: mean non-festive weekly_units in the 12 weeks before `week`, for qualifying SKUs."""
    window = weekly[weekly["week_no"].between(week - WINDOW, week - 1) & (weekly["is_festive_week"] == 0)]
    stats = window.groupby("sku_id")["weekly_units"].agg(["mean", "size"])
    return stats.loc[stats["size"] >= MIN_WEEKS, "mean"]


def festive_multipliers(origin, weekly=None):
    """R3 and R4: mean festive ratio per (category, festival_label), using weeks <= origin only."""
    weekly = load_weekly() if weekly is None else weekly
    past = weekly[weekly["week_no"] <= origin]
    parts = []
    for week, rows in past[past["is_festive_week"] == 1].groupby("week_no"):
        base = baseline(past, week)
        rows = rows[rows["sku_id"].isin(base.index)]
        parts.append(rows.assign(ratio=rows["weekly_units"] / rows["sku_id"].map(base)))
    return pd.concat(parts).groupby(["category", "festival_label"])["ratio"].mean()


def make_forecast(origin):
    """R5: forecast the 4 weeks after `origin` for every qualifying SKU."""
    weekly = load_weekly()
    past = weekly[weekly["week_no"] <= origin]
    base = baseline(past, origin + 1)
    multipliers = festive_multipliers(origin, past)
    skus = past.groupby("sku_id").agg(category=("category", "first"), price_inr=("price_inr", "last"))
    skus = skus.loc[base.index].assign(baseline_units=base).reset_index()
    weeks = load_weeks()
    weeks = weeks[weeks["week_no"].between(origin + 1, origin + HORIZON)]
    out = skus.merge(weeks, how="cross")
    out["multiplier"] = [1.0 if label == "" else multipliers[(cat, label)]
                         for cat, label in zip(out["category"], out["festival_label"])]
    out["forecast_units"] = out["baseline_units"] * out["multiplier"]
    out["value_inr"] = out["forecast_units"] * out["price_inr"]
    return out[["sku_id", "week_no", "week_start", "festival_label", "baseline_units",
                "multiplier", "forecast_units", "price_inr", "value_inr"]]


def main():
    """Save the forecast at origin 144 and print the cluster totals."""
    result = make_forecast(ORIGIN)
    result.to_csv(OUT_FILE, index=False)
    print(len(result), "rows saved to", OUT_FILE)
    totals = result.groupby(["week_no", "week_start", "festival_label"])[["forecast_units", "value_inr"]].sum()
    print(totals.round(0).astype(int).reset_index().to_string(index=False))
    print("4-week total:", f"{result.forecast_units.sum():,.0f} units, INR {result.value_inr.sum():,.0f}")
    master = pd.read_csv("data/sku_master.csv")
    left_out = master[~master["sku_id"].isin(result["sku_id"])]
    print("Cold-start SKUs left out:", ", ".join(left_out["sku_id"] + " " + left_out["sku_name"]))


if __name__ == "__main__":
    main()
