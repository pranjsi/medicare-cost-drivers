"""Download the CMS Medicare Geographic Variation Public Use File.

The raw file (~58 MB) is not committed to the repo; run this once
before scripts/prepare_data.py.

Source dataset: "Medicare Geographic Variation - by National, State & County"
https://data.cms.gov/summary-statistics-on-use-and-payments/
medicare-geographic-comparisons/medicare-geographic-variation-by-national-state-county
"""

import urllib.request
from pathlib import Path

URL = (
    "https://data.cms.gov/sites/default/files/2026-04/"
    "cc600d1e-d475-4b0e-80dc-1f64c01ca68c/"
    "2014-2024%20Original%20Medicare%20Geographic%20Variation%20Public%20Use%20File.csv"
)
DEST = Path(__file__).resolve().parents[1] / "data" / "raw" / "medicare_geo_variation_2014_2024.csv"


def main() -> None:
    DEST.parent.mkdir(parents=True, exist_ok=True)
    if DEST.exists():
        print(f"already present: {DEST}")
        return
    print("downloading ~58 MB from data.cms.gov ...")
    urllib.request.urlretrieve(URL, DEST)
    print(f"saved to {DEST}")


if __name__ == "__main__":
    main()
