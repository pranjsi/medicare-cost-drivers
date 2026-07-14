# Tableau Public Dashboard Spec — Medicare Cost Drivers

Goal: one polished dashboard that demonstrates the advanced Tableau techniques on
your resume — **LOD expressions, parameters, set actions, performance-minded design** —
while telling the cost-driver story from the README.

Data sources (connect as text files, then relate on `state`):
- `data/clean/state_spending_long.csv` (main)
- `data/clean/state_profile.csv`
- `data/clean/county_latest.csv` (separate sheet/map)
- `data/clean/national_trend.csv` (reference line)

## Dashboard: "What Drives Medicare Spending Variation?"

### Sheet 1 — Choropleth map (county_latest)
- Map of `total_stdzd_pymt_pc` by county (Tableau recognizes the 5-digit `fips`
  field as County geographic role — set it manually if not auto-detected).
- Diverging color centered on the national median (~$12.1K).
- **Technique showcased:** map layers + a highlight-on-hover state border layer.

### Sheet 2 — State ranking bar chart (state_profile, latest year)
- Bars: `total_stdzd_pymt_pc` per state, sorted descending.
- **LOD:** reference line from `{FIXED : AVG([total_stdzd_pymt_pc])}` (national avg
  ignoring state filter) — labels "US average," stays put when states are filtered.
- **Set + set action:** a "Selected States" set; clicking bars adds/removes states
  and drives Sheet 3. This is the set-action demo.
- Color bars by in/out of set.

### Sheet 3 — Category decomposition (state_spending_long)
- Stacked or side-by-side bars: `stdzd_pymt_pc` by `service_category` for the
  states in the Selected States set vs. the national average per category.
- **LOD:** `[Category National Avg] = {FIXED [service_category], [year]: AVG([stdzd_pymt_pc])}`
  then `[vs National] = AVG([stdzd_pymt_pc]) - AVG([Category National Avg])`
  → a diverging "excess spending by category" view. This is the money chart:
  it shows *which categories* make an expensive state expensive.

### Sheet 4 — Trend lines (state_spending_long + national_trend)
- Line chart 2014–2024 of per-capita spend; one line per selected state, bold
  reference line for national. Annotate the 2020 COVID dip (−4.5%).

### Parameter (dashboard-wide)
- `p_metric`: switch Sheets 1–2 between `total_stdzd_pymt_pc`, `ip_stays_per_1000`,
  `er_visits_per_1000` via a CASE calculated field — the parameter-action demo.

### Layout & polish
- Title with the 2.4× headline; short caption citing CMS + "standardized payments"
  (shows you understand the data, recruiters in healthcare will notice).
- Floating legend, mobile layout check, hide all unused worksheets.
- Keep extracts small: the four CSVs total <2 MB — instant load, no performance excuses.

### Publish checklist
- [ ] Publish to Tableau Public with a clean name: "Medicare Geographic Variation — Cost Drivers"
- [ ] Paste the public link into README.md (replace the placeholder) and push
- [ ] Add the Tableau Public profile link to pranjsi.github.io and the resume header
