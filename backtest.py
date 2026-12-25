"""Part C: backtest at three origins, accuracy tables and the accuracy band."""
import pandas as pd

from forecast import OUT_FILE, load_weekly, make_forecast

ORIGINS = (94, 113, 134)


def ape(actual, forecast):
    """Absolute percentage error, in percent."""
    return abs(actual - forecast) / actual * 100


def run_backtest():
    """C1: compare the model and the no-uplift forecast with actual weekly units."""
    parts = [make_forecast(origin).assign(origin=origin) for origin in ORIGINS]
    weekly = load_weekly()[["sku_id", "week_no", "category", "weekly_units"]]
    out = pd.concat(parts).merge(weekly, on=["sku_id", "week_no"], validate="many_to_one")
    out = out.rename(columns={"weekly_units": "actual_units"})
    out["no_uplift_units"] = out["baseline_units"]
    out["ape_model"] = ape(out["actual_units"], out["forecast_units"])
    out["ape_no_uplift"] = ape(out["actual_units"], out["no_uplift_units"])
    return out


def accuracy_tables(bt):
    """C2: print MAPE overall, festive versus non-festive, by category and by origin."""
    cols = ["ape_model", "ape_no_uplift"]
    print("Overall MAPE:", bt[cols].mean().round(2).to_dict())
    kind = bt["festival_label"].ne("").map({True: "festive", False: "non-festive"}).rename("weeks")
    for key in (kind, "category", "origin"):
        table = bt.groupby(key)[cols].mean().round(2)
        table["rows"] = bt.groupby(key).size()
        print(table.reset_index().to_string(index=False))


def accuracy_band(bt):
    """C3: print the error distribution and return the band factors."""
    e = (bt["actual_units"] - bt["forecast_units"]) / bt["forecast_units"]
    mu, s = e.mean(), e.std(ddof=1)
    low, high = 1 + mu - 1.96 * s, 1 + mu + 1.96 * s
    print(f"mu {mu:.4f}, s {s:.4f}, band factors {low:.4f} to {high:.4f}")
    for k in (1, 2):
        print(f"share within mu +/- {k}s: {100 * e.between(mu - k * s, mu + k * s).mean():.1f}%")
    inside = bt["actual_units"].between(bt["forecast_units"] * low, bt["forecast_units"] * high)
    print(f"actuals inside the band: {100 * inside.mean():.1f}%")
    return low, high


def main():
    """Save the backtest and add the band to the 4-week forecast."""
    bt = run_backtest()
    bt.to_csv("outputs/backtest.csv", index=False)
    print(len(bt), "rows saved to outputs/backtest.csv")
    accuracy_tables(bt)
    low, high = accuracy_band(bt)
    fc = pd.read_csv(OUT_FILE, keep_default_na=False)
    fc["lower_units"] = fc["forecast_units"] * low
    fc["upper_units"] = fc["forecast_units"] * high
    fc.to_csv(OUT_FILE, index=False)
    print(f"4-week band: {fc.lower_units.sum():,.0f} to {fc.upper_units.sum():,.0f} units, "
          f"INR {(fc.lower_units * fc.price_inr).sum():,.0f} to {(fc.upper_units * fc.price_inr).sum():,.0f}")


if __name__ == "__main__":
    main()
