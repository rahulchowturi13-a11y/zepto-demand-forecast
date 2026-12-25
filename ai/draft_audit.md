# D2. Audit of the assistant's draft

The draft (`ai/draft_uplift.sql`) was run unchanged on the raw tables. Seven defects were found.

| # | Defect | Proof | Fix |
| --- | --- | --- | --- |
| 1 | Wrong week: it uses week 95 as Diwali | calendar.csv labels week 95 (21 Oct 2024) "Diwali run-up"; "Diwali" is week 96 (28 Oct 2024) | Find the week by its label |
| 2 | Wrong base window: weeks 83 to 94 | The 12 weeks before week 96 are 84 to 95 | Window = Diwali week - 12 to Diwali week - 1 |
| 3 | Festive weeks are left in the base, against the request | Weeks 86, 88, 92 and 93 in its window have is_festive_week = 1 | Keep only is_festive_week = 0 (7 base weeks remain) |
| 4 | The join drops messy SKU IDs | 188 rows holding 15,581 units in weeks 83 to 95 have lower-case or trailing-space IDs that match nothing in sku_master | Use the cleaned IDs |
| 5 | Entry errors are counted as sales | SKU012 shows 4,347 units on 28 Sep 2024 (week 91); no valid day passes 384 | Blank values above 1,000 (rule A1.4) |
| 6 | Duplicate rows are counted twice | 50 exact duplicates in the file, 1 of them in weeks 83 to 95 | Drop duplicates (rule A1.1) |
| 7 | SUM treats blank days as zero sales | 22 rows in weeks 83 to 95 have blank units_sold | Use weekly_units = 7 x average recorded day (R1) |

## Draft output (raw tables)

```
     category  diwali_week_units  base_units  uplift
    Beverages             3415.0      3036.0    1.12
Diyas & Decor             1905.0      1280.0    1.49
   Dry Fruits             1953.0      1192.0    1.64
       Snacks             4829.0      3545.0    1.36
      Staples             4112.0      4034.0    1.02
       Sweets             2362.0      1600.0    1.48
```

## Corrected output (weekly_demand)

`ai/corrected_uplift.sql`:

```
     category  week_no  diwali_week_units  base_units  base_weeks  uplift
    Beverages       96             3970.0      3383.0           7    1.17
Diyas & Decor       96             3033.0       942.0           7    3.22
   Dry Fruits       96             2689.0      1184.0           7    2.27
       Snacks       96             6813.0      3683.0           7    1.85
      Staples       96             5162.0      4060.0           7    1.27
       Sweets       96             3670.0      1493.0           7    2.46
```

## Before and after

| Category | Draft uplift | Corrected uplift |
| --- | --- | --- |
| Beverages | 1.12 | 1.17 |
| Diyas & Decor | 1.49 | 3.22 |
| Dry Fruits | 1.64 | 2.27 |
| Snacks | 1.36 | 1.85 |
| Staples | 1.02 | 1.27 |
| Sweets | 1.48 | 2.46 |

The corrected values are higher mainly because the draft measured the run-up week instead of Diwali and divided by a base that included four festive weeks. Diyas & Decor changes most because the 4,347-unit entry error also inflated its base.
