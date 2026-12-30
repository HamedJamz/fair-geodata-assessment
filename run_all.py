#!/usr/bin/env python3
"""Run the study: assess -> analyse, from the metadata snapshot in data/raw/ (no network).

    python run_all.py             offline, reproduces results/
    python run_all.py --refetch   also fetch the same DOIs from DataCite again and list
                                  what changed since the snapshot (data/refetch/)

The optional F-UJI step (scripts/03_run_fuji.py) must be run before this script.
"""
import argparse
import subprocess
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--refetch", action="store_true", help="compare the snapshot with DataCite today")
steps = ["02_assess_metadata.py", "04_analyse.py"]
if ap.parse_args().refetch:
    steps.insert(0, "01_harvest_datacite.py")
for step in steps:
    print(f"\n===== {step} =====", flush=True)
    subprocess.run([sys.executable, str(here / "scripts" / step)], check=True)
