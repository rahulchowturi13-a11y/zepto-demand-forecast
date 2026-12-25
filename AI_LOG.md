# E4. AI log

The checks in this table were run by Claude.

| Task | Tool | What was asked | What was checked | What was changed |
| --- | --- | --- | --- | --- |
| A1 to A3 | Claude | "Do the complete project" with the brief | 30,374 rows become 30,324; 96 IDs become 33; 12 values blanked; 254 blanks; 4,332 weekly rows | Nothing |
| B1 to B3 | Claude | Same request | 120 rows; week 147 is labelled "Diwali"; three cold-start SKUs left out | Nothing |
| C1 to C3 | Claude | Same request | 360 rows; each origin filters out later weeks | Nothing |
| D1 to D3 | Claude | Same request | Every defect has a query result or count behind it | Nothing |
| E1 | Claude | "Write the TO WRITE sections" | Figures compared with the CSV outputs; 227 words | Nothing |
| E2, E3, E5 | Claude | Same request as A1 | 12 cold-start rows; all scripts run in order from a clean copy; supplied scripts match the brief line by line | cold_start.py was added for E3 |

Claude drafted all code, SQL and written answers, including the decision memo.

**Checks by the student:** [YOUR CHECK: what you ran, recalculated and changed]

## Analysis limits

- The data is synthetic and covers one cluster.
- It has no stock-out, promotion, competitor or weather information, so causes of misses are unknown.
- Each festival has only two or three past occurrences.
- The three new SKUs have only two non-festive weeks each.
