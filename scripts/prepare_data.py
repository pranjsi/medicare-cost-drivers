"""Prepare CMS Medicare Geographic Variation data for analysis and Tableau.

Input:  data/raw/medicare_geo_variation_2014_2024.csv
        (CMS "Medicare Geographic Variation - by National, State & County"
        Public Use File, 2014-2024 release.
        Source: https://data.cms.gov/summary-statistics-on-use-and-payments/
                medicare-geographic-comparisons/
                medicare-geographic-variation-by-national-state-county)

Outputs (data/clean/):
    state_profile.csv       one row per state-year: total standardized
                            per-capita spend, demographics, utilization
    state_spending_long.csv one row per state-year-service-category
                            (long/tidy format - loads straight into Tableau)
    county_latest.csv       one row per county for the latest year, with
                            FIPS codes for Tableau's built-in county maps
    national_trend.csv      national totals per year for context lines

Notes:
    - "Standardized" payments remove Medicare's geographic price
      adjustments, so differences reflect utilization and care mix,
      not local price levels. That is what makes cross-state
      comparison meaningful.
    - CMS suppresses small cells with '*'; these become NaN here.
"""

from pathlib import Path

import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
CLEAN = Path(__file__).resolve().parents[1] / "data" / "clean"

# Service categories: column prefix -> readable label
SERVICE_CATEGORIES = {
    "IP": "Inpatient Hospital",
    "OP": "Outpatient Hospital",
    "ASC": "Ambulatory Surgical Center",
    "SNF": "Skilled Nursing Facility",
    "IRF": "Inpatient Rehab Facility",
    "LTCH": "Long-Term Care Hospital",
    "HH": "Home Health",
    "HOSPC": "Hospice",
    "EM": "Evaluation & Management",
    "PRCDRS": "Procedures",
    "TESTS": "Tests",
    "IMGNG": "Imaging",
    "DME": "Durable Medical Equipment",
    "OP_DLYS": "Outpatient Dialysis",
    "FQHC_RHC": "FQHC / Rural Health Clinic",
    "AMBLNC": "Ambulance",
    "TRTMNTS": "Treatments",
}

PROFILE_COLS = {
    "BENES_OM_CNT": "beneficiaries_original_medicare",
    "MA_PRTCPTN_RATE": "ma_participation_rate",
    "BENE_AVG_AGE": "avg_age",
    "BENE_FEML_PCT": "pct_female",
    "BENE_DUAL_PCT": "pct_dual_eligible",
    "TOT_MDCR_STDZD_PYMT_PC": "total_stdzd_pymt_pc",
    "TOT_MDCR_PYMT_PC": "total_actual_pymt_pc",
    "IP_CVRD_STAYS_PER_1000_BENES": "ip_stays_per_1000",
    "ER_VISITS_PER_1000_BENES": "er_visits_per_1000",
}


def load_raw() -> pd.DataFrame:
    path = RAW / "medicare_geo_variation_2014_2024.csv"
    df = pd.read_csv(path, low_memory=False, na_values=["*", ""])
    # Every payment/utilization column arrives as text; coerce to numeric.
    id_cols = ["BENE_GEO_LVL", "BENE_GEO_DESC", "BENE_AGE_LVL"]
    for col in df.columns:
        if col not in id_cols:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


# CMS includes aggregate/unknown pseudo-states we exclude from state-level cuts
NON_STATES = {"Territory", "ZZ", "XX"}


def state_profile(df: pd.DataFrame) -> pd.DataFrame:
    st = df[
        (df.BENE_GEO_LVL == "State")
        & (df.BENE_AGE_LVL == "All")
        & (~df.BENE_GEO_DESC.isin(NON_STATES))
    ].copy()
    keep = ["YEAR", "BENE_GEO_DESC"] + list(PROFILE_COLS)
    keep = [c for c in keep if c in st.columns]
    out = st[keep].rename(columns={"BENE_GEO_DESC": "state", "YEAR": "year", **PROFILE_COLS})
    return out.sort_values(["state", "year"])


def state_spending_long(df: pd.DataFrame) -> pd.DataFrame:
    st = df[
        (df.BENE_GEO_LVL == "State")
        & (df.BENE_AGE_LVL == "All")
        & (~df.BENE_GEO_DESC.isin(NON_STATES))
    ].copy()
    rows = []
    for prefix, label in SERVICE_CATEGORIES.items():
        pc_col = f"{prefix}_MDCR_STDZD_PYMT_PC"
        if pc_col not in st.columns:
            continue
        part = st[["YEAR", "BENE_GEO_DESC", pc_col]].rename(
            columns={"YEAR": "year", "BENE_GEO_DESC": "state", pc_col: "stdzd_pymt_pc"}
        )
        part["service_category"] = label
        rows.append(part)
    out = pd.concat(rows, ignore_index=True)
    return out.sort_values(["state", "year", "service_category"])


def county_latest(df: pd.DataFrame) -> pd.DataFrame:
    latest = int(df.YEAR.max())
    ct = df[
        (df.BENE_GEO_LVL == "County")
        & (df.BENE_AGE_LVL == "All")
        & (df.YEAR == latest)
    ].copy()
    keep = {
        "BENE_GEO_DESC": "county",
        "BENE_GEO_CD": "fips",
        "BENES_OM_CNT": "beneficiaries_original_medicare",
        "BENE_AVG_AGE": "avg_age",
        "BENE_DUAL_PCT": "pct_dual_eligible",
        "MA_PRTCPTN_RATE": "ma_participation_rate",
        "TOT_MDCR_STDZD_PYMT_PC": "total_stdzd_pymt_pc",
        "IP_MDCR_STDZD_PYMT_PC": "inpatient_stdzd_pymt_pc",
        "OP_MDCR_STDZD_PYMT_PC": "outpatient_stdzd_pymt_pc",
        "SNF_MDCR_STDZD_PYMT_PC": "snf_stdzd_pymt_pc",
        "HH_MDCR_STDZD_PYMT_PC": "home_health_stdzd_pymt_pc",
        "EM_MDCR_STDZD_PYMT_PC": "em_stdzd_pymt_pc",
        "IP_CVRD_STAYS_PER_1000_BENES": "ip_stays_per_1000",
        "ER_VISITS_PER_1000_BENES": "er_visits_per_1000",
    }
    keep = {k: v for k, v in keep.items() if k in ct.columns}
    out = ct[["YEAR"] + list(keep)].rename(columns={"YEAR": "year", **keep})
    out["state"] = out["county"].str.split("-").str[0]
    # 5-digit FIPS string so Tableau maps counties correctly
    out["fips"] = out["fips"].astype("Int64").astype(str).str.zfill(5)
    return out


def national_trend(df: pd.DataFrame) -> pd.DataFrame:
    nat = df[(df.BENE_GEO_LVL == "National") & (df.BENE_AGE_LVL == "All")].copy()
    keep = ["YEAR", "TOT_MDCR_STDZD_PYMT_PC", "BENES_OM_CNT", "MA_PRTCPTN_RATE"]
    keep = [c for c in keep if c in nat.columns]
    out = nat[keep].rename(
        columns={
            "YEAR": "year",
            "TOT_MDCR_STDZD_PYMT_PC": "total_stdzd_pymt_pc",
            "BENES_OM_CNT": "beneficiaries_original_medicare",
            "MA_PRTCPTN_RATE": "ma_participation_rate",
        }
    )
    return out.sort_values("year")


def main() -> None:
    CLEAN.mkdir(parents=True, exist_ok=True)
    df = load_raw()

    outputs = {
        "state_profile.csv": state_profile(df),
        "state_spending_long.csv": state_spending_long(df),
        "county_latest.csv": county_latest(df),
        "national_trend.csv": national_trend(df),
    }
    for name, frame in outputs.items():
        frame.to_csv(CLEAN / name, index=False)
        print(f"wrote data/clean/{name}: {frame.shape[0]:,} rows x {frame.shape[1]} cols")


if __name__ == "__main__":
    main()
