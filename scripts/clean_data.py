"""Build data/storm_events_2016_2025.csv from the raw NOAA files in data/raw/.

Run from the project root:  python scripts/clean_data.py
Prints a cleaning log whose numbers are quoted in the report.
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import storm_data as sd  # noqa: E402

RAW = sorted((ROOT / "data" / "raw").glob("StormEvents_details-*.csv.gz"))
OUT = ROOT / "data" / "storm_events_2016_2025.csv"


def main() -> None:
    raw = pd.concat([pd.read_csv(f, low_memory=False) for f in RAW], ignore_index=True)
    print(f"raw rows: {len(raw):,}  columns: {raw.shape[1]}  files: {len(RAW)}")

    in_states = raw["STATE"].str.upper().isin(sd.STATE_ABBR)
    print(f"rows outside 50 states + DC (marine zones, lakes, territories): {(~in_states).sum():,}")
    print(f"missing DAMAGE_PROPERTY: {raw['DAMAGE_PROPERTY'].isna().sum():,}  "
          f"missing DAMAGE_CROPS: {raw['DAMAGE_CROPS'].isna().sum():,}")
    print(f"missing BEGIN_LAT (zone-based events): {raw['BEGIN_LAT'].isna().sum():,}")

    df = sd.clean_raw_noaa(raw)
    df.to_csv(OUT, index=False)

    print(f"\nclean rows: {len(df):,}  columns: {df.shape[1]}  -> {OUT.name} "
          f"({OUT.stat().st_size / 1e6:.1f} MB)")
    print(f"years {df.year.min()}-{df.year.max()}, states {df.state_abbr.nunique()}, "
          f"event types {df.event_type.nunique()}, hazard groups {df.hazard_group.nunique()}")
    print(f"total damage ${df.total_damage_usd.sum() / 1e9:,.1f}B, deaths {df.deaths.sum():,}, "
          f"injuries {df.injuries.sum():,}")
    print(f"negative/unknown durations set to NaN: {df.duration_hours.isna().sum():,}")
    print(f"missing lat/lon kept as NaN: {df.begin_lat.isna().sum():,}")
    print("\nby hazard group:")
    print(df.groupby("hazard_group").agg(events=("event_id", "count"),
                                         damage_B=("total_damage_usd", lambda s: round(s.sum() / 1e9, 1)),
                                         deaths=("deaths", "sum"), injuries=("injuries", "sum"))
          .sort_values("damage_B", ascending=False).to_string())


if __name__ == "__main__":
    main()
