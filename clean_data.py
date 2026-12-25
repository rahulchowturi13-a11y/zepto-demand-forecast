"""Part A1: clean the raw daily sales and print row and SKU counts around every rule."""
import pandas as pd

RAW_FILE = "data/raw_daily_sales.csv"
CLEAN_FILE = "data/clean_daily_sales.csv"
MAX_DAILY_UNITS = 1000


def counts(df):
    """Return the row count and the number of distinct sku_id values."""
    return f"{len(df):,} rows, {df['sku_id'].nunique()} SKU IDs"


def main():
    """Apply the five cleaning rules in order and save the clean table."""
    df = pd.read_csv(RAW_FILE)

    before = counts(df)
    df = df.drop_duplicates().copy()
    print(f"Rule 1 duplicates: {before} -> {counts(df)}")

    before = counts(df)
    fixed = df["sku_id"].str.strip().str.upper()
    changed = int((fixed != df["sku_id"]).sum())
    df["sku_id"] = fixed
    print(f"Rule 2 sku_id: {before} -> {counts(df)}; {changed:,} IDs changed")

    before = counts(df)
    as_text = df["selling_price"].astype(str)
    had_symbol = int((~as_text.str.fullmatch(r"\d+")).sum())
    df["price_inr"] = as_text.str.replace(r"^(Rs\.\s*|₹)", "", regex=True).astype(int)
    print(f"Rule 3 price: {before} -> {counts(df)}; {had_symbol:,} prices had a symbol; "
          f"max prices per SKU: {df.groupby('sku_id')['price_inr'].nunique().max()}")

    before = counts(df)
    too_big = df["units_sold"] > MAX_DAILY_UNITS
    df.loc[too_big, "units_sold"] = float("nan")
    print(f"Rule 4 entry errors: {before} -> {counts(df)}; {int(too_big.sum())} values blanked; "
          f"max now {df['units_sold'].max():.0f}")

    print(f"Rule 5 blanks kept: {counts(df)} -> {counts(df)}; {int(df['units_sold'].isna().sum())} blank units_sold")
    df[["sale_date", "sku_id", "units_sold", "price_inr"]].to_csv(CLEAN_FILE, index=False)


if __name__ == "__main__":
    main()
