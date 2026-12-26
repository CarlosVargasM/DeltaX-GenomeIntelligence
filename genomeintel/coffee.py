"""Compare KASP marker calls with the unmodified, CC0 WCR reference panel.
Similarity is exploratory; no automatic variety authentication or diagnostic claim.
"""
import argparse
import csv
import gzip
import io
import hashlib
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path
import re

DEFAULT = Path(__file__).resolve().parent.parent / "data/references/coffee"
GENOTYPE = re.compile(r"[ACGT]:[ACGT]")

def normalize(value):
    if value is None or not isinstance(value,str):
        raise ValueError("Genotype calls must be strings")
    value=value.strip().upper()
    if not value:
        return ""
    if not GENOTYPE.fullmatch(value):
        raise ValueError("Unexpected WCR genotype call: "+value)
    return ":".join(sorted(value.split(":")))

def load_panel(directory=DEFAULT):
    directory=Path(directory)
    manifest=json.loads((directory/"manifest.json").read_text())
    path=directory/manifest["file"]
    compressed=path.read_bytes()
    if hashlib.sha256(compressed).hexdigest()!=manifest["archive_sha256"] or len(compressed)!=manifest["archive_bytes"]:
        raise ValueError("WCR archive integrity mismatch")
    data=gzip.decompress(compressed)
    if hashlib.sha256(data).hexdigest()!=manifest["sha256"] or len(data)!=manifest["bytes"]:
        raise ValueError("WCR panel integrity mismatch")
    with io.StringIO(data.decode("utf-8-sig"),newline="") as f:
        reader=csv.DictReader(f)
        markers=reader.fieldnames[6:]
        if markers!=manifest["markers"] or len(markers)!=manifest["marker_count"] or len(set(markers))!=len(markers):
            raise ValueError("Unexpected marker columns")
        rows=list(reader)
    if len(rows)!=manifest["rows"] or dict(Counter(r["Variety"] for r in rows))!=manifest["raw_variety_labels"]:
        raise ValueError("Unexpected record count or labels")
    ids=Counter(r["num"] for r in rows)
    if len(ids)!=manifest["distinct_raw_sample_ids"] or {k:v for k,v in ids.items() if v>1}!=manifest["repeated_raw_sample_ids"]:
        raise ValueError("Unexpected repeated reference identifiers")
    for number,r in enumerate(rows, start=2):
        if not r["num"] or not r["Variety"]:
            raise ValueError("Missing reference sample identifier or label")
        r["_source_line"]=number
        r["_id_repeated"]=ids[r["num"]]>1
        for m in markers:
            normalize(r[m])
    if sum(not r[m] for r in rows for m in markers)!=manifest["missing_calls"]:
        raise ValueError("Unexpected missing call count")
    return markers,rows

def rank(profile,markers,rows,exclude_id=None):
    unknown=set(profile)-set(markers)
    if unknown:
        raise ValueError("Unknown markers: "+", ".join(sorted(unknown)))
    query={m:normalize(v) for m,v in profile.items()}
    calls={m:v for m,v in query.items() if v}
    scored=[]
    for row in rows:
        if row["num"]==exclude_id:
            continue
        comparisons=[(v,normalize(row[m])) for m,v in calls.items() if row[m]]
        if not comparisons:
            continue
        matches=sum(a==b for a,b in comparisons)
        shared=len(comparisons)
        scored.append((Fraction(matches,shared),shared,row,matches))
    if not scored:
        return {"status":"no_comparable_markers","query_calls":len(calls),"top_reference_samples":[],"top_variety_labels":[]}
    score,coverage=max((s[0],s[1]) for s in scored)
    best=[{"sample_id":row["num"],"source_line":row["_source_line"],"raw_id_repeated":row["_id_repeated"],"variety_label":row["Variety"],"matches":n,"compared":shared,
           "mismatches":shared-n,"concordance":float(frac)}
          for frac,shared,row,n in scored if (frac,shared)==(score,coverage)]
    return {"status":"exploratory_reference_similarity","query_calls":len(calls),
            "panel_markers":len(markers),"top_reference_samples":best,
            "top_variety_labels":sorted({r["variety_label"] for r in best}),
            "candidates_compared":len(scored),
            "interpretation":"Reference concordance only; not a validated identification. Coverage, marker calibration, missingness and population sampling matter."}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--directory",type=Path,default=DEFAULT)
    sub=p.add_subparsers(dest="command",required=True)
    sub.add_parser("validate")
    compare=sub.add_parser("compare")
    compare.add_argument("profile",type=Path,help="JSON mapping of marker IDs to WCR-format calls; blank means missing")
    compare.add_argument("--exclude-reference-id")
    a=p.parse_args()
    markers,rows=load_panel(a.directory)
    if a.command=="validate":
        print(json.dumps({"valid":True,"samples":len(rows),"marker_count":len(markers),
                          "raw_variety_labels":len({r['Variety'] for r in rows}),"distinct_raw_ids":len({r['num'] for r in rows}),"repeated_raw_ids":len({r['num'] for r in rows if r['_id_repeated']})}))
    else:
        print(json.dumps(rank(json.loads(a.profile.read_text()),markers,rows,a.exclude_reference_id),indent=2,ensure_ascii=False))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
