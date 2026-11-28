# Power BI validation checklist (expected values)

The DAX measures in this report **could not be executed in the environment that built it** (Power BI Desktop and the Analysis Services engine are Windows-only). The values below were computed independently with pandas from `data/cleaned/`, using the same business definitions as the measures. After you open the project in Power BI Desktop, set the slicers shown in each column and compare the visual values with this table.

If a number differs, check (1) the slicer selection, (2) that the data refreshed, and (3) the measure definition in the Model view. Please treat a mismatch as a bug to fix, not as something to ignore.

## How to test
1. Open `powerbi/*.pbip` in Power BI Desktop (see `powerbi/README.md`).
2. Go to the Overview page, clear all slicers, and compare the **No filter** column.
3. Apply the slicer combination named in each other column and compare again.
4. Tick the checklist at the bottom as you go.

## Expected values

| Measure | No filter | Region = West, Segment = Champions | Year = 2025 |
| --- | --- | --- | --- |
| Revenue | $697,116 | $125,372 | $467,358 |
| Order Count | 4,623 | 789 | 3,083 |
| Active Customers | 650 | 73 | 537 |
| Avg Order Value | $150.79 | $158.90 | $151.59 |
| Orders per Customer | 7.11 | 10.81 | 5.74 |
| Repeat Customers | 503 | 73 | 443 |
| Repeat Purchase Rate | 77.38% | 100.00% | 82.50% |
| New Customers (first order in selected period) | 650 | 73 | 248 |
| Yearly Retention 2024 to 2025 (ignores the Year slicer) | 71.89% | 100.00% | 71.89% |
| At-risk Customers | 93 | 0 | 93 |
| Est 3-Yr CLV Total | $1,190,813 | $274,814 | $1,190,813 |

Avg Days Between Orders (no filter) should show 42.7. Champions Revenue Share (no filter) = 72.05%.

## Tick list
- [ ] Project opens without errors (Power Query loads the embedded data on the first refresh)
- [ ] All 5 pages render with no red "can't display this visual" icons
- [ ] No-filter KPI values match the first column
- [ ] Each slicer combination above matches
- [ ] Cross-filtering works (click a bar and the other visuals update; the donut/bar visuals marked "NoFilter" in the interaction settings do not filter the line chart)
- [ ] Relationships view shows the star schema documented in `powerbi/README.md`
- [ ] Save a copy as `.pbix` (File > Save as) if you want a single-file version
