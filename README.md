# What Drives Medicare Spending Variation Across the US?

A cost-driver analysis of the CMS **Medicare Geographic Variation** Public Use File
(2014–2024): why does one state spend **2.4×** more per beneficiary than another,
even after removing regional price differences?

**Stack:** Python (pandas) for data prep · SQL (DuckDB) for analysis · Tableau Public for the dashboard

> 📊 **Interactive dashboard:** _Tableau Public link coming soon_

---

## Why this dataset

CMS publishes **standardized** payments — Medicare's geographic price adjustments are
removed, so remaining variation reflects **utilization and care mix**, not local prices.
That makes it one of the few public datasets where cross-state spending comparisons are
methodologically sound. It's the same data behind decades of "geographic variation"
health-policy research.

## Key findings (2024, standardized per-capita spending)

**1. The spread is wide — and persistent.**
Florida tops all states at **$14,680** per beneficiary; Hawaii is lowest among the 50
states at **$8,622** (1.7×). Including territories, the Virgin Islands floor of $6,126
puts the full range at **2.4×**. The same states anchor both ends across all 11 years.

**2. The gap is broad-based, but post-acute care punches above its weight.**
Decomposing the highest-vs-lowest state gap by service category: Treatments (15%),
Inpatient (15%), Outpatient (13%), and E&M (11%) contribute most in dollar terms —
but **Skilled Nursing + Home Health together contribute ~16%** of the gap despite
being ~10% of spending. High-spend states use dramatically more post-acute care
(Home Health: $755 vs $108 per capita — a 7× difference), echoing the classic
Dartmouth Atlas findings.

**3. Where the money is moving: site-of-care shift.**
2014→2024 growth by category shows Durable Medical Equipment (+151%), Ambulatory
Surgical Centers (+144%), and drug Treatments (+136%) growing fastest, while
Long-Term Care Hospitals (−45%) and Outpatient Dialysis (−25%) shrink. Inpatient —
still the biggest category — grew just 9% in 11 years: care keeps migrating out
of the hospital.

**4. COVID's signature is unmistakable.**
National per-capita spending fell **−4.5% in 2020** — the only decline in the series —
then rebounded **+7.7% in 2021**. Growth has run hot since (+5–7%/yr vs. ~3% pre-COVID).

**5. A null result worth knowing: dual-eligible share doesn't predict state spending.**
Grouping states into quartiles by share of dual-eligible (Medicare + Medicaid)
beneficiaries shows essentially flat average spending (~$11.8–12.2K) across quartiles —
a good reminder that individual-level risk factors don't automatically aggregate into
state-level cost differences.

## Repo structure

```
├── scripts/
│   ├── download_data.py      # fetch the ~58 MB CMS PUF (not committed)
│   ├── prepare_data.py       # clean → tidy CSVs (suppression handling, FIPS, long format)
│   └── run_analysis.py       # execute the SQL suite, write outputs/
├── sql/
│   └── cost_driver_analysis.sql   # 6 analysis queries (window fns, decomposition, quartiles)
├── data/clean/               # Tableau-ready CSVs (committed — small)
├── outputs/                  # query results as CSV
└── docs/
    └── tableau_dashboard_spec.md  # dashboard design plan
```

## Reproduce

```bash
pip install pandas duckdb
python scripts/download_data.py
python scripts/prepare_data.py
python scripts/run_analysis.py
```

## Data notes & caveats

- Original (fee-for-service) Medicare only; Medicare Advantage spending is not included.
  MA participation ranges widely by state, which is itself a variation story.
- CMS suppresses small cells (`*`); these are treated as missing, not zero.
- County FIPS codes are zero-padded to 5 digits for mapping tools.
- "Treatments," "Procedures," etc. follow CMS Part B service-category definitions.

## Source

Centers for Medicare & Medicaid Services, *Medicare Geographic Variation – by National,
State & County* Public Use File, 2014–2024 release (updated May 2026).
[data.cms.gov](https://data.cms.gov/summary-statistics-on-use-and-payments/medicare-geographic-comparisons/medicare-geographic-variation-by-national-state-county)

---

*Built by [Pranjal Singh](https://pranjsi.github.io) — Senior BI Developer.
Feedback and questions welcome: singhpranjal09@gmail.com*
