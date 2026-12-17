"""Resolve numeric IDs from a local JSON catalog without a store request."""
from pathlib import Path
import argparse
import json
import sys


def resolve(ids, catalog):
    output = {}
    for raw in ids:
        key = raw.strip()
        if not key:
            continue
        if not key.isascii() or not key.isdigit() or not 0 < int(key) < 2**32:
            raise ValueError("Invalid identifier")
        key = str(int(key))
        value = catalog.get(key)
        if isinstance(value, dict):
            output[key] = {k: value[k] for k in ("name", "type", "platforms") if k in value}
        else:
            output[key] = {"name": None}
    return output


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("catalog", type=Path)
    args = p.parse_args()
    try:
        source = json.loads(args.catalog.read_text(encoding="utf-8"))
        if not isinstance(source, dict):
            raise ValueError
        print(json.dumps(resolve(sys.stdin, source), indent=2, ensure_ascii=False))
    except (OSError, ValueError):
        sys.exit("Check the catalog and numeric app IDs.")
