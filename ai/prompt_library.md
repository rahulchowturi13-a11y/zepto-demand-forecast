# Prompt library

## D1. Prompt for the festive multiplier (R2, R3, R4)

**Task:** Write one SQLite query that returns the festive multiplier for each category and festival label, using data up to week 144.

**Context:**
- Table `weekly_demand`, one row per SKU and week: `sku_id` TEXT, `week_no` INTEGER, `week_start` TEXT (YYYY-MM-DD), `is_festive_week` INTEGER (0 or 1), `festival_label` TEXT (NULL in non-festive weeks), `weekly_units` REAL, `price_inr` INTEGER.
- Table `sku_master`: `sku_id` TEXT, `sku_name` TEXT, `category` TEXT, `launch_date` TEXT.
- `sku_id` is already clean and matches across both tables.

**Constraints:**
1. Baseline of a SKU for week W = mean `weekly_units` of its rows with `is_festive_week = 0` and `week_no` from W-12 to W-1.
2. A SKU counts for week W only if it has at least 4 such rows.
3. Ratio for a festive week W = `weekly_units` in W / baseline for W.
4. Multiplier = mean of all ratios for the same category and `festival_label`, with `week_no` <= 144.
5. Use only the columns listed. Use nothing after week 144. List assumptions instead of guessing.

**Format:** the query first, then a table with `category`, `festival_label`, `multiplier` (2 decimals) and `n_ratios`, then the list of assumptions.

## D3. Library entry

| Field | Entry |
| --- | --- |
| Name | Event uplift by group |
| Use When | You need the size of an event week against normal weeks, by group |
| Inputs | {clean_table}, {group_column}, {units_column}, {week_column}, {event_label}, {event_year}, {event_flag_column}, {window_weeks}, {calendar_table} |
| Prompt | "Using only {clean_table} and {calendar_table}, find the week of {event_label} in {event_year} from the label, not from a typed week number. For each {group_column}, divide total {units_column} in that week by the average weekly total over the {window_weeks} weeks before it, leaving out weeks where {event_flag_column} = 1. Return the group, event week number, event units, base units, number of base weeks and the ratio to 2 decimals. List assumptions instead of guessing." |
| Check Before Sending | See below |
| Last Updated | 25 December 2026 |

**Check Before Sending**, one check for each defect found in D2:

- [ ] The event week number was looked up in the calendar by its label (defect 1)
- [ ] The base window is the {window_weeks} weeks just before the event week (defect 2)
- [ ] Festive weeks are left out of the base, and the number of base weeks is shown (defect 3)
- [ ] Every ID matches the master table, so the join drops no rows (defect 4)
- [ ] Entry errors above the daily limit are removed (defect 5)
- [ ] Exact duplicate rows are removed (defect 6)
- [ ] Blank days are averaged over, not summed as zero (defect 7)
