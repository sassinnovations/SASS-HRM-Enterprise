"""Shared canonical screen inventory for feature guidance and diagnostics."""
import csv
from pathlib import Path

REGISTRY = Path(__file__).resolve().parent.parent / 'docs' / 'FEATURE_SCREEN_DATABASE_CONTRACTS.csv'
FEATURE_ALIASES = {'helpdesk': 'requestdesk'}


def canonical_feature_key(key: str) -> str:
    return FEATURE_ALIASES.get(key, key)


def canonical_feature_contracts() -> list[dict[str, str]]:
    with REGISTRY.open(encoding='utf-8-sig', newline='') as handle:
        return [row for row in csv.DictReader(handle) if row['feature_key'] not in FEATURE_ALIASES]
