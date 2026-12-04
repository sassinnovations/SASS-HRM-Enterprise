"""Refresh the app's IANA identifier catalog from the installed Python tzdata wheel."""
import json
from importlib.resources import files
from pathlib import Path

import tzdata

root = Path(__file__).resolve().parents[1]
ids = sorted(set(files(tzdata).joinpath("zones").read_text(encoding="utf-8").split()))
target = root / "web/src/iana-timezones.json"
target.write_text(json.dumps({"version": tzdata.IANA_VERSION, "zones": ids}, indent=2) + "\n", encoding="utf-8")
print(f"{tzdata.IANA_VERSION}: {len(ids)} identifiers")
