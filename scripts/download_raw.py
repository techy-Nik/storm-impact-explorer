"""Download the raw NOAA Storm Events 'details' files (2016-2025) into data/raw/.

Source: NOAA National Centers for Environmental Information (NCEI), Storm Events
Database, bulk CSV files. Public domain (U.S. Government work).
"""
import re
import sys
import urllib.request
from pathlib import Path

BASE = "https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/"
YEARS = range(2016, 2026)
OUT = Path(__file__).resolve().parent.parent / "data" / "raw"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    listing = urllib.request.urlopen(BASE, timeout=60).read().decode()
    for year in YEARS:
        names = sorted(set(re.findall(
            rf"StormEvents_details-ftp_v1\.0_d{year}_c\d+\.csv\.gz", listing)))
        if not names:
            sys.exit(f"No details file found for {year}")
        name = names[-1]  # latest revision
        dest = OUT / name
        if dest.exists():
            print("have", name)
            continue
        print("downloading", name)
        urllib.request.urlretrieve(BASE + name, dest)


if __name__ == "__main__":
    main()
