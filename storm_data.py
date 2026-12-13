"""Data loading, cleaning and aggregation for the Storm Impact Explorer.

The app accepts two kinds of upload:
  1. A cleaned file in this project's schema (e.g. data/storm_events_2016_2025.csv).
  2. One or more *raw* NOAA Storm Events "details" files
     (StormEvents_details-ftp_v1.0_dYYYY_cYYYYMMDD.csv[.gz]) straight from
     https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/
Both paths end in the same tidy DataFrame, so every chart is generated from
whatever file the user uploads.
"""
from __future__ import annotations

import base64
import gzip
import io

import numpy as np
import pandas as pd

# --------------------------------------------------------------------------- #
# Reference tables
# --------------------------------------------------------------------------- #
STATE_ABBR = {
    "ALABAMA": "AL", "ALASKA": "AK", "ARIZONA": "AZ", "ARKANSAS": "AR",
    "CALIFORNIA": "CA", "COLORADO": "CO", "CONNECTICUT": "CT", "DELAWARE": "DE",
    "DISTRICT OF COLUMBIA": "DC", "FLORIDA": "FL", "GEORGIA": "GA", "HAWAII": "HI",
    "IDAHO": "ID", "ILLINOIS": "IL", "INDIANA": "IN", "IOWA": "IA", "KANSAS": "KS",
    "KENTUCKY": "KY", "LOUISIANA": "LA", "MAINE": "ME", "MARYLAND": "MD",
    "MASSACHUSETTS": "MA", "MICHIGAN": "MI", "MINNESOTA": "MN", "MISSISSIPPI": "MS",
    "MISSOURI": "MO", "MONTANA": "MT", "NEBRASKA": "NE", "NEVADA": "NV",
    "NEW HAMPSHIRE": "NH", "NEW JERSEY": "NJ", "NEW MEXICO": "NM", "NEW YORK": "NY",
    "NORTH CAROLINA": "NC", "NORTH DAKOTA": "ND", "OHIO": "OH", "OKLAHOMA": "OK",
    "OREGON": "OR", "PENNSYLVANIA": "PA", "RHODE ISLAND": "RI",
    "SOUTH CAROLINA": "SC", "SOUTH DAKOTA": "SD", "TENNESSEE": "TN", "TEXAS": "TX",
    "UTAH": "UT", "VERMONT": "VT", "VIRGINIA": "VA", "WASHINGTON": "WA",
    "WEST VIRGINIA": "WV", "WISCONSIN": "WI", "WYOMING": "WY",
}

# U.S. Census Bureau regions
_REGIONS = {
    "Northeast": "CT ME MA NH RI VT NJ NY PA",
    "Midwest": "IL IN MI OH WI IA KS MN MO NE ND SD",
    "South": "DE DC FL GA MD NC SC VA WV AL KY MS TN AR LA OK TX",
    "West": "AZ CO ID MT NV NM UT WY AK CA HI OR WA",
}
STATE_REGION = {ab: reg for reg, states in _REGIONS.items() for ab in states.split()}
REGIONS = list(_REGIONS)

# NOAA's ~55 event types collapsed into 9 hazard families an emergency
# manager plans around (each family maps to a different kind of response).
HAZARD_GROUPS = {
    "Tornado": ["Tornado", "Funnel Cloud", "Waterspout"],
    "Thunderstorm & Wind": [
        "Thunderstorm Wind", "High Wind", "Strong Wind", "Lightning", "Dust Storm",
        "Dust Devil", "Marine Thunderstorm Wind", "Marine High Wind",
        "Marine Strong Wind", "Marine Lightning",
    ],
    "Hail": ["Hail", "Marine Hail"],
    "Flood": ["Flash Flood", "Flood", "Heavy Rain", "Debris Flow", "Lakeshore Flood"],
    "Tropical & Coastal": [
        "Hurricane (Typhoon)", "Hurricane", "Tropical Storm", "Tropical Depression",
        "Storm Surge/Tide", "Coastal Flood", "High Surf", "Rip Current", "Sneakerwave",
        "Seiche", "Tsunami", "Marine Hurricane/Typhoon", "Marine Tropical Storm",
        "Marine Tropical Depression", "Astronomical Low Tide",
    ],
    "Winter & Cold": [
        "Winter Storm", "Winter Weather", "Heavy Snow", "Ice Storm", "Lake-Effect Snow",
        "Blizzard", "Avalanche", "Sleet", "Frost/Freeze", "Cold/Wind Chill",
        "Extreme Cold/Wind Chill", "Freezing Fog",
    ],
    "Heat & Drought": ["Heat", "Excessive Heat", "Drought"],
    "Wildfire": ["Wildfire", "Dense Smoke"],
    "Other": ["Dense Fog", "Marine Dense Fog", "Volcanic Ashfall", "Volcanic Ash"],
}
EVENT_TO_GROUP = {e.lower(): g for g, evs in HAZARD_GROUPS.items() for e in evs}

# Fixed hazard order = fixed categorical color slot (validated for CVD on the
# adjacent pairlist). "Other" is folded into neutral gray, never a 9th hue.
HAZARD_COLORS = {
    "Flood": "#2a78d6",
    "Heat & Drought": "#eb6834",
    "Tropical & Coastal": "#1baf7a",
    "Hail": "#eda100",
    "Tornado": "#e87ba4",
    "Thunderstorm & Wind": "#008300",
    "Winter & Cold": "#6250d6",
    "Wildfire": "#e34948",
    "Other": "#a9a8a2",
}
HAZARD_ORDER = list(HAZARD_COLORS)

MONTH_ABBR = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
_SEASON = {12: "Winter", 1: "Winter", 2: "Winter", 3: "Spring", 4: "Spring",
           5: "Spring", 6: "Summer", 7: "Summer", 8: "Summer", 9: "Fall",
           10: "Fall", 11: "Fall"}

DEFAULT_MIN_DAMAGE = 25_000  # USD; events below this AND with no casualties are dropped

CLEAN_COLUMNS = [
    "event_id", "begin_date", "year", "month", "season", "state", "state_abbr",
    "region", "county_zone", "event_type", "hazard_group", "deaths", "injuries",
    "property_damage_usd", "crop_damage_usd", "total_damage_usd", "duration_hours",
    "tor_ef_scale", "source", "begin_lat", "begin_lon",
]

# Metrics the user can switch between (column, label, number format)
METRICS = {
    "total_damage_usd": "Damage (USD)",
    "deaths": "Deaths",
    "injuries": "Injuries",
    "events": "Significant events",
}


# --------------------------------------------------------------------------- #
# Cleaning
# --------------------------------------------------------------------------- #
def parse_damage(value) -> float:
    """Convert NOAA damage strings such as '10.00K', '2.5M', '1B' to dollars."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return 0.0
    s = str(value).strip().upper().replace(",", "")
    if not s:
        return 0.0
    mult = {"H": 1e2, "K": 1e3, "M": 1e6, "B": 1e9}
    if s[-1] in mult:
        num = s[:-1]
        try:
            return float(num) * mult[s[-1]] if num else 0.0
        except ValueError:
            return 0.0
    try:
        return float(s)
    except ValueError:
        return 0.0


def hazard_group_for(event_type: str) -> str:
    return EVENT_TO_GROUP.get(str(event_type).strip().lower(), "Other")


def _title_state(s: pd.Series) -> pd.Series:
    return s.str.title().str.replace(" Of ", " of ", regex=False)


def clean_raw_noaa(raw: pd.DataFrame, min_damage: float = DEFAULT_MIN_DAMAGE) -> pd.DataFrame:
    """Clean one or more concatenated raw NOAA 'details' files."""
    df = raw.copy()
    df.columns = [c.strip().upper() for c in df.columns]

    # 1. Keep the 50 states + DC (drops marine zones, Great Lakes, territories)
    df["STATE"] = df["STATE"].astype(str).str.strip().str.upper()
    df = df[df["STATE"].isin(STATE_ABBR)]

    # 2. Damage strings -> numbers; casualties = direct + indirect
    prop = df["DAMAGE_PROPERTY"].map(parse_damage)
    crop = df["DAMAGE_CROPS"].map(parse_damage)
    num = lambda c: pd.to_numeric(df.get(c, 0), errors="coerce").fillna(0)
    deaths = num("DEATHS_DIRECT") + num("DEATHS_INDIRECT")
    injuries = num("INJURIES_DIRECT") + num("INJURIES_INDIRECT")

    # 3. Dates (NOAA format '16-NOV-24 02:30:00'); duration in hours
    begin = pd.to_datetime(df["BEGIN_DATE_TIME"], format="%d-%b-%y %H:%M:%S", errors="coerce")
    end = pd.to_datetime(df["END_DATE_TIME"], format="%d-%b-%y %H:%M:%S", errors="coerce")
    duration = (end - begin).dt.total_seconds() / 3600
    duration = duration.where(duration >= 0)

    out = pd.DataFrame({
        "event_id": df["EVENT_ID"].astype("int64"),
        "begin_date": begin.dt.strftime("%Y-%m-%d"),
        "year": begin.dt.year,
        "month": begin.dt.month,
        "state": _title_state(df["STATE"]),
        "state_abbr": df["STATE"].map(STATE_ABBR),
        "county_zone": df["CZ_NAME"].astype(str).str.title(),
        "event_type": df["EVENT_TYPE"].astype(str).str.strip(),
        "deaths": deaths.astype(int),
        "injuries": injuries.astype(int),
        "property_damage_usd": prop.round(0),
        "crop_damage_usd": crop.round(0),
        "duration_hours": duration.round(2),
        "tor_ef_scale": df.get("TOR_F_SCALE"),
        "source": df.get("SOURCE"),
        "begin_lat": pd.to_numeric(df.get("BEGIN_LAT"), errors="coerce"),
        "begin_lon": pd.to_numeric(df.get("BEGIN_LON"), errors="coerce"),
    })
    out = out.dropna(subset=["year", "month"])
    out["total_damage_usd"] = out["property_damage_usd"] + out["crop_damage_usd"]

    # 4. Keep "significant" events: damage >= threshold OR any casualty
    keep = (out["total_damage_usd"] >= min_damage) | ((out["deaths"] + out["injuries"]) > 0)
    out = out[keep]
    return finalize(out)


def finalize(df: pd.DataFrame) -> pd.DataFrame:
    """Fill derived columns, fix types and order; shared by both upload paths."""
    df = df.copy()
    df["year"] = df["year"].astype(int)
    df["month"] = df["month"].astype(int)
    df["season"] = df["month"].map(_SEASON)
    if "state_abbr" not in df or df["state_abbr"].isna().all():
        df["state_abbr"] = df["state"].str.upper().map(STATE_ABBR)
    df["region"] = df["state_abbr"].map(STATE_REGION)
    if "hazard_group" not in df or df["hazard_group"].isna().any():
        df["hazard_group"] = df["event_type"].map(hazard_group_for)
    for c in ["deaths", "injuries"]:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0).astype(int)
    for c in ["property_damage_usd", "crop_damage_usd", "total_damage_usd", "duration_hours",
              "begin_lat", "begin_lon"]:
        if c not in df:
            df[c] = np.nan
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["property_damage_usd"] = df["property_damage_usd"].fillna(0)
    df["crop_damage_usd"] = df["crop_damage_usd"].fillna(0)
    df["total_damage_usd"] = df["total_damage_usd"].fillna(
        df["property_damage_usd"] + df["crop_damage_usd"])
    for c in ["county_zone", "tor_ef_scale", "source", "event_id", "begin_date"]:
        if c not in df:
            df[c] = np.nan
    df = df.dropna(subset=["state_abbr"])
    return df[CLEAN_COLUMNS].sort_values(["begin_date", "event_id"]).reset_index(drop=True)


# --------------------------------------------------------------------------- #
# Upload handling
# --------------------------------------------------------------------------- #
class SchemaError(ValueError):
    pass


def _read_bytes(name: str, raw: bytes) -> pd.DataFrame:
    if name.lower().endswith(".gz") or raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    return pd.read_csv(io.BytesIO(raw), low_memory=False)


def load_upload(contents: list[str], filenames: list[str]) -> tuple[pd.DataFrame, str]:
    """Decode dcc.Upload contents (one or many files) into the tidy schema.

    Returns (df, description_of_what_was_done).
    """
    frames = []
    for content, name in zip(contents, filenames):
        _, b64 = content.split(",", 1)
        try:
            frames.append(_read_bytes(name, base64.b64decode(b64)))
        except Exception as exc:  # noqa: BLE001 - surface any parse error to the user
            raise SchemaError(f"Could not read '{name}' as CSV ({exc}).") from exc
    raw = pd.concat(frames, ignore_index=True)
    return from_dataframe(raw)


def from_dataframe(raw: pd.DataFrame) -> tuple[pd.DataFrame, str]:
    cols_upper = {c.strip().upper() for c in raw.columns}
    raw_needed = {"STATE", "EVENT_TYPE", "BEGIN_DATE_TIME", "DAMAGE_PROPERTY", "EVENT_ID"}
    if raw_needed <= cols_upper:
        df = clean_raw_noaa(raw)
        return df, (f"Raw NOAA file detected: cleaned {len(raw):,} rows to "
                    f"{len(df):,} significant events.")

    lower = {c: c.strip().lower() for c in raw.columns}
    df = raw.rename(columns=lower)
    if "begin_date" in df and ("year" not in df or "month" not in df):
        d = pd.to_datetime(df["begin_date"], errors="coerce")
        df["year"], df["month"] = d.dt.year, d.dt.month
    if "total_damage_usd" not in df and {"property_damage_usd", "crop_damage_usd"} <= set(df):
        df["total_damage_usd"] = df["property_damage_usd"] + df["crop_damage_usd"]
    required = {"year", "month", "state", "event_type", "deaths", "injuries", "total_damage_usd"}
    missing = sorted(required - set(df))
    if missing:
        raise SchemaError(
            "This file doesn't look like storm-event data. Missing column(s): "
            + ", ".join(missing)
            + ". Upload the project CSV or a raw NOAA StormEvents_details file.")
    df["state"] = _title_state(df["state"].astype(str).str.strip())
    df = finalize(df.dropna(subset=["year", "month"]))
    return df, f"Loaded {len(df):,} events."


# --------------------------------------------------------------------------- #
# Aggregations used by the charts
# --------------------------------------------------------------------------- #
def metric_series(df: pd.DataFrame, metric: str) -> pd.Series:
    return pd.Series(1, index=df.index) if metric == "events" else df[metric]


def by_state(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby(["state_abbr", "state"], as_index=False).agg(
        total_damage_usd=("total_damage_usd", "sum"), deaths=("deaths", "sum"),
        injuries=("injuries", "sum"), events=("event_id", "count"))
    return g


def by_year_hazard(df: pd.DataFrame, metric: str) -> pd.DataFrame:
    tmp = df.assign(_v=metric_series(df, metric))
    return tmp.groupby(["year", "hazard_group"], as_index=False)["_v"].sum().rename(
        columns={"_v": "value"})


def by_event_type(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby(["event_type", "hazard_group"], as_index=False).agg(
        total_damage_usd=("total_damage_usd", "sum"), deaths=("deaths", "sum"),
        injuries=("injuries", "sum"), events=("event_id", "count"))
    g["casualties"] = g["deaths"] + g["injuries"]
    return g


def clock_cells(df: pd.DataFrame, metric: str) -> list[dict]:
    """Month x hazard-group grid for the custom D3 hazard clock."""
    tmp = df.assign(_v=metric_series(df, metric))
    g = tmp.groupby(["hazard_group", "month"])["_v"].sum()
    cells = []
    for hz in HAZARD_ORDER:
        for m in range(1, 13):
            cells.append({"hazard": hz, "month": m, "value": float(g.get((hz, m), 0.0))})
    return cells
