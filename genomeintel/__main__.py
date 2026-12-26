"""Read-only catalog validation and filtering."""
import argparse
import json
from pathlib import Path
import unicodedata
from urllib.parse import urlparse

DEFAULT = Path(__file__).resolve().parent.parent / "data" / "sources.json"

def canonical(value):
    if not isinstance(value, str):
        raise ValueError("Expected text")
    return "".join(c for c in unicodedata.normalize("NFKD", value.casefold().strip())
                   if not unicodedata.combining(c))

def validate(payload):
    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        raise ValueError("Unsupported catalog schema")
    rows = payload.get("sources")
    if not isinstance(rows, list) or not rows:
        raise ValueError("Empty or invalid sources")
    seen = set()
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Invalid source")
        for key in ("id", "name", "url", "notes", "ingestion_status", "terms_status"):
            if not isinstance(row.get(key), str) or not row[key].strip():
                raise ValueError("Missing or invalid " + key)
        if row["id"] in seen:
            raise ValueError("Duplicate source: " + row["id"])
        seen.add(row["id"])
        u = urlparse(row["url"])
        if u.scheme != "https" or not u.hostname or u.username or u.password:
            raise ValueError("Invalid source URL")
        for key in ("crops", "kinds"):
            values = row.get(key)
            if not isinstance(values, list) or not values or any(not isinstance(v, str) or not v.strip() for v in values):
                raise ValueError("Invalid " + key)
        if row["ingestion_status"] != "catalogado":
            raise ValueError("This reference catalog may not claim ingestion")
        if row["terms_status"] != "verificar_por_dataset":
            raise ValueError("Unverified dataset terms")
    return rows

def load(path=DEFAULT):
    return validate(json.loads(Path(path).read_text(encoding="utf-8")))

def select(rows, crop=None, kind=None):
    return [row for row in rows
            if (crop is None or "*" in row["crops"] or canonical(crop) in map(canonical, row["crops"]))
            and (kind is None or canonical(kind) in map(canonical, row["kinds"]))]

def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--catalog", type=Path, default=DEFAULT)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("validate")
    ls = sub.add_parser("list")
    ls.add_argument("--crop")
    ls.add_argument("--kind")
    args = parser.parse_args(argv)
    try:
        rows = load(args.catalog)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Error: {exc}\n")
    if args.command == "validate":
        print(json.dumps({"valid": True, "sources": len(rows)}))
    else:
        print(json.dumps(select(rows, args.crop, args.kind), ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
