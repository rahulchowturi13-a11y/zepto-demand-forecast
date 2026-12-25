# Zepto: SKU-Level Demand-Forecasting Model

A 4-week demand forecast (6 October to 2 November 2025) for 30 SKUs of one Mumbai dark-store cluster, with a backtested error band. All data is synthetic.

## Run order

Python 3 with pandas and NumPy. Run from the repository root:

```
python generate_data.py
python clean_data.py
python run_sql.py sql/01_weekly_demand.sql data/weekly_demand.csv
python forecast.py
python backtest.py
python run_sql.py sql/02_rank_forecast.sql
python run_sql.py sql/03_cold_start.sql
python cold_start.py
python run_sql.py ai/draft_uplift.sql
python run_sql.py ai/corrected_uplift.sql
```

Run `backtest.py` after `forecast.py`, because it adds `lower_units` and `upper_units` to `outputs/forecast_next4w.csv`.

## A1. Cleaning

```
Rule 1 duplicates: 30,374 rows, 96 SKU IDs -> 30,324 rows, 96 SKU IDs
Rule 2 sku_id: 30,324 rows, 96 SKU IDs -> 30,324 rows, 33 SKU IDs; 2,143 IDs changed
Rule 3 price: 30,324 rows, 33 SKU IDs -> 30,324 rows, 33 SKU IDs; 24,188 prices had a symbol; max prices per SKU: 1
Rule 4 entry errors: 30,324 rows, 33 SKU IDs -> 30,324 rows, 33 SKU IDs; 12 values blanked; max now 384
Rule 5 blanks kept: 30,324 rows, 33 SKU IDs -> 30,324 rows, 33 SKU IDs; 254 blank units_sold
```

## A2. Weekly table

`sql/01_weekly_demand.sql` gives 4,332 rows: 30 SKUs x 144 weeks, plus 3 SKUs x 4 weeks. SQL `AVG` skips blanks, which is what definition R1 asks for.

## A3. Data-quality log

| Rule | Rows affected | Check that proves the fix |
| --- | --- | --- |
| 1. Drop exact duplicates | 50 rows removed | 30,374 rows become 30,324 |
| 2. Strip and uppercase sku_id | 2,143 IDs changed | 96 distinct IDs become 33, the number in sku_master.csv |
| 3. Price text to whole number | 24,188 prices had "₹" or "Rs." | Every SKU has exactly one price |
| 4. units_sold above 1,000 set blank | 12 values | The largest remaining value is 384 |
| 5. Other blanks stay blank | 242 values, 254 blank in total | Blank count is 254 before and after saving |

Blank `units_sold`:

- **Do I need this column?** Yes, every later result is built on it.
- **What does a blank mean?** Sales were not recorded, or the entry was an error. It does not mean zero sales.
- **Would filling it invent information?** Yes. A 0 would pull the weekly average down and any other number would be a made-up sale. R1 averages the recorded days instead.

## B2. The forecast (origin 144)

```
120 rows saved to outputs/forecast_next4w.csv
 week_no week_start festival_label  forecast_units  value_inr
     145 2025-10-06                          17604    6908891
     146 2025-10-13  Diwali run-up           23751    9592995
     147 2025-10-20         Diwali           29852   12222899
     148 2025-10-27    Post-Diwali           16501    6245979
4-week total: 87,707 units, INR 34,970,763
Cold-start SKUs left out: SKU031 Dark Chocolate Gift Box, SKU032 Sugar-Free Mithai Box, SKU033 Eco Clay Diya Set
```

## B3. Top 3 SKUs per category by 4-week value

```
     category  category_rank sku_id             sku_name  units_4w  value_4w_inr  share_of_category_pct
    Beverages              1 SKU025   Rose Sharbat 750ml    3882.0     1009205.0                   30.5
    Beverages              2 SKU024  Coconut Water 200ml    2607.0      860389.0                   26.0
    Beverages              3 SKU022   Filter Coffee 250g    4908.0      760681.0                   23.0
Diyas & Decor              1 SKU012   Rangoli Colour Set    2231.0     1070670.0                   37.1
Diyas & Decor              2 SKU011 Clay Diya Pack of 12    1641.0      878183.0                   30.4
Diyas & Decor              3 SKU015  Torana Door Hanging    1617.0      363876.0                   12.6
   Dry Fruits              1 SKU006         Almonds 500g    1812.0     1938768.0                   24.5
   Dry Fruits              2 SKU007         Cashews 500g    1830.0     1894293.0                   23.9
   Dry Fruits              3 SKU008         Raisins 500g    1749.0     1609152.0                   20.3
       Snacks              1 SKU016     Namkeen Mix 400g    6054.0     1119986.0                   36.6
       Snacks              2 SKU020  Masala Peanuts 200g    3287.0      591581.0                   19.4
       Snacks              3 SKU018          Chakli 250g    4531.0      475725.0                   15.6
      Staples              1 SKU029            Sugar 1kg    5475.0     3449487.0                   28.4
      Staples              2 SKU026     Sunflower Oil 1L    3447.0     2982038.0                   24.6
      Staples              3 SKU030           Ghee 500ml    4818.0     2794611.0                   23.0
       Sweets              1 SKU005     Rasgulla Tin 1kg    2345.0     1582579.0                   27.9
       Sweets              2 SKU004 Motichoor Ladoo 500g    2830.0     1273620.0                   22.5
       Sweets              3 SKU002      Soan Papdi 500g    1520.0     1254076.0                   22.1
```

## C2. Accuracy (backtest at origins 94, 113 and 134)

| Cut | Rows | Model MAPE | No-uplift MAPE | What it shows |
| --- | --- | --- | --- | --- |
| Overall | 360 | 8.81% | 16.22% | Adding festive multipliers almost halves the average error |
| Festive weeks | 150 | 10.39% | 28.17% | The gain comes entirely from festive weeks, which are still harder to forecast |
| Non-festive weeks | 210 | 7.69% | 7.69% | Identical by design, because the multiplier is 1 |

| Category | Model MAPE | No-uplift MAPE |
| --- | --- | --- |
| Beverages | 7.93% | 11.05% |
| Diyas & Decor | 10.07% | 20.11% |
| Dry Fruits | 10.10% | 18.59% |
| Snacks | 8.70% | 16.27% |
| Staples | 8.17% | 9.21% |
| Sweets | 7.92% | 22.10% |

By category, the uplift helps most for Sweets (14.18 points) and least for Staples (1.04 points), whose demand changes little at festivals.

## C3. Accuracy band

Relative error e = (actual - forecast) / forecast over 360 rows: mean 0.0192, sample standard deviation 0.1115.

| Check | Result | Benchmark |
| --- | --- | --- |
| Within mean +/- 1 s | 66.9% | 68% |
| Within mean +/- 2 s | 96.9% | 95% |
| Actuals inside the band | 96.7% | 95% |

Band: forecast x 0.8007 to forecast x 1.2377. Verdict: the errors are close to a normal shape and the band held 96.7% of past actuals, so it is usable for one SKU in one week. It was measured on the same 360 rows that set it, so expect slightly less on new weeks.

```
360 rows saved to outputs/backtest.csv
Overall MAPE: {'ape_model': 8.81, 'ape_no_uplift': 16.22}
      weeks  ape_model  ape_no_uplift  rows
    festive      10.39          28.17   150
non-festive       7.69           7.69   210
     category  ape_model  ape_no_uplift  rows
    Beverages       7.93          11.05    60
Diyas & Decor      10.07          20.11    60
   Dry Fruits      10.10          18.59    60
       Snacks       8.70          16.27    60
      Staples       8.17           9.21    60
       Sweets       7.92          22.10    60
 origin  ape_model  ape_no_uplift  rows
     94       9.70          25.55   120
    113       8.61          12.14   120
    134       8.13          10.98   120
mu 0.0192, s 0.1115, band factors 0.8007 to 1.2377
share within mu +/- 1s: 66.9%
share within mu +/- 2s: 96.9%
actuals inside the band: 96.7%
4-week band: 70,225 to 108,558 units, INR 28,000,126 to 43,284,519
```

The 4-week total band adds up the SKU-level edges. It assumes every SKU misses in the same direction at once, so it is wider than the likely range of the total.

## E2. Model card

**What is forecast:** weekly units and INR value for 30 SKUs in one Mumbai cluster, weeks 145 to 148 (6 October to 2 November 2025).

**Data:** 144 weeks of daily sales, 2 January 2023 to 5 October 2025, from the supplied script.

**Method:**
1. Weekly units = 7 x the average recorded day.
2. Baseline = mean of non-festive weeks in the last 12.
3. Festive ratio = festive-week units / baseline.
4. Multiplier = mean ratio per category and festival, using past weeks only.
5. Forecast = baseline x multiplier.

**Accuracy bounds:** MAPE is 8.81% overall, 10.39% in festive weeks and 7.69% in other weeks, against 16.22% overall without uplift. The band is 0.8007 to 1.2377 times the forecast and held 96.7% of backtest actuals.

**Drift risks:**

| Risk | Metric to watch | Re-fit when |
| --- | --- | --- |
| Error grows | Average ape of the latest 4 weeks | Above 13.2% (1.5 x 8.81%) |
| Demand level shifts | Mean relative error of the latest 4 weeks | Beyond +/- 10% |
| Festive behaviour changes | Share of festive-week actuals outside the band | Above 10% |

**Limitations:**
- The data is synthetic, so results say nothing about Zepto's real demand.
- Each festival has only two or three past occurrences, so multipliers rest on few weeks.
- The baseline lags a growing trend: past actuals were 1.9% above forecast on average. Stock-outs and promotions are not in the data.

## E3. Cold-start SKUs

**(a)** `sql/03_cold_start.sql`:

```
sku_id                sku_name  non_festive_weeks
SKU031 Dark Chocolate Gift Box                  2
SKU032   Sugar-Free Mithai Box                  2
SKU033       Eco Clay Diya Set                  2
```

**(b)** `outputs/forecast_cold_start.csv` has 12 rows. 4-week totals:

| SKU | Units | INR |
| --- | --- | --- |
| SKU031 Dark Chocolate Gift Box | 3,550 | 2,218,611 |
| SKU032 Sugar-Free Mithai Box | 2,927 | 1,405,086 |
| SKU033 Eco Clay Diya Set | 2,271 | 420,069 |
| Total | 8,748 | 4,043,766 |

**(c)** Navratri check, weeks 143 and 144: predictions were too low all but once, with a mean ape of 14.7%. The multipliers already include these two weeks for the 30 main SKUs, so this check is easier than a true forecast.

**(d)** Baselines with intervals are in the output below. Trust these three far less than the 30 main SKUs: each baseline rests on n = 2 weeks, against up to 12. The intervals are about 13% to 23% either side. With n = 2, a t-multiplier (12.71 rather than 1.96) would make each interval about 6.5 times wider, so these intervals are optimistic. Order small and review weekly.

```
12 rows saved; total 8,748 units, INR 4,043,766
        forecast_units  value_inr
sku_id                           
SKU031          3550.0  2218611.0
SKU032          2927.0  1405086.0
SKU033          2271.0   420069.0
Navratri check
 sku_id  week_no  weekly_units  predicted  ape
SKU031      143         886.0      764.8 13.7
SKU031      144         718.0      764.8  6.5
SKU032      143         804.0      630.7 21.6
SKU032      144         791.0      630.7 20.3
SKU033      143         409.0      337.4 17.5
SKU033      144         370.0      337.4  8.8
mean ape 14.7%
Intervals
 sku_id  n_weeks  baseline_units   sd  half   low  high
SKU031        2           613.0 59.4  82.3 530.7 695.3
SKU032        2           505.5 84.1 116.6 388.9 622.1
SKU033        2           304.5 43.1  59.8 244.7 364.3
```

## Other files

- D1 and D3: `ai/prompt_library.md`. D2: `ai/draft_audit.md`, with its queries in `ai/draft_uplift.sql` and `ai/corrected_uplift.sql`.
- E1: `docs/decision_memo.md`. E4: `AI_LOG.md`.
- `cold_start.py` and the two SQL files in `ai/` are additions to the layout in the brief.
