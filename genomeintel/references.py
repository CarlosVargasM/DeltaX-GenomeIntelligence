"""Retrieve and verify versioned, public plant plastid reference FASTA records."""
import argparse
import gzip
import hashlib
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
DEFAULT = ROOT / "data" / "references" / "chloroplast"
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
ACCESSION = re.compile(r"NC_\d+\.\d+")
DNA = re.compile(r"[ACGTRYSWKMBDHVN]+")
def digest(data):
    return hashlib.sha256(data).hexdigest()

def source_url(accession):
    if not ACCESSION.fullmatch(accession):
        raise ValueError(f"Expected versioned RefSeq nucleotide accession: {accession}")
    return EUTILS + "?" + urlencode({"db":"nuccore","id":accession,"rettype":"fasta","retmode":"text","tool":"DeltaX_GenomeIntelligence"})

def parse_fasta(data, accession, expected_length, organism):
    lines = data.decode("ascii").splitlines()
    if not lines or not lines[0].startswith(">"+accession+" "):
        raise ValueError("FASTA header accession mismatch")
    if organism.casefold() not in lines[0].casefold() or "chloroplast" not in lines[0].casefold():
        raise ValueError("Unexpected organism or organelle")
    sequence = "".join(lines[1:]).upper()
    if not DNA.fullmatch(sequence) or len(sequence) != expected_length:
        raise ValueError("Invalid DNA characters or unexpected length")
    return {
        "header": lines[0][1:],
        "base_count": len(sequence),
        "gc_bases": sequence.count("G") + sequence.count("C"),
        "ambiguous_bases": len(sequence)-sum(sequence.count(b) for b in "ACGT"),
        "sequence_sha256": digest(sequence.encode("ascii")),
    }

def request_data(url):
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers={"User-Agent":"DeltaX-GenomeIntelligence/0.2"}),timeout=45) as response:
                return response.read()
        except HTTPError as exc:
            if exc.code not in {429,500,502,503,504} or attempt == 2:
                raise
            delay = exc.headers.get("Retry-After","")
            time.sleep(float(delay) if delay.isdigit() else 2**(attempt+1))
        except (URLError, TimeoutError):
            if attempt == 2:
                raise
            time.sleep(2**(attempt+1))
    raise RuntimeError("Unreachable")

def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def write_json(path, data):
    Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False)+"\n",encoding="utf-8")

def download(references, directory):
    directory = Path(directory)
    directory.mkdir(parents=True,exist_ok=True)
    entries = []
    failures = []
    for row in references:
        accession = row["accession"]
        try:
            url = source_url(accession)
            data = request_data(url)
            facts = parse_fasta(data, accession, row["expected_length"], row["organism"])
            compressed = gzip.compress(data, mtime=0)
            name = accession + ".fasta.gz"
            path = directory / name
            if path.exists() and path.read_bytes() != compressed:
                raise ValueError("Existing archive differs; investigate before replacing")
            path.write_bytes(compressed)
            entry = dict(row, **facts, filename=name, source_url=url, source_id="ncbi-genbank",
                         retrieved_at=datetime.now(timezone.utc).isoformat(),
                         source_record_url="https://www.ncbi.nlm.nih.gov/nuccore/"+accession,
                         raw_sha256=digest(data), archive_sha256=digest(compressed),
                         archive_bytes=len(compressed), evidence_type="public_reference_plastome",
                         status="verificado_integridad",
                         terms_url="https://www.ncbi.nlm.nih.gov/genbank/about/")
            entries.append(entry)
            print(f"{accession}: {facts['base_count']} bp verified",flush=True)
        except Exception as exc:
            failures.append({"accession":accession,"error":str(exc)})
            print(f"{accession}: FAILED {exc}",flush=True)
        finally:
            time.sleep(.4)
    manifest = {"schema_version":1,"records":entries,"failures":failures}
    write_json(directory/"manifest.json",manifest)
    return manifest

def verify(directory):
    directory=Path(directory)
    manifest=read_json(directory/"manifest.json")
    records=manifest["records"]
    seen=set()
    for row in records:
        accession=row["accession"]
        if accession in seen or not ACCESSION.fullmatch(accession) or row["filename"] != accession+".fasta.gz":
            raise ValueError("Duplicate or invalid accession/filename")
        seen.add(accession)
        compressed=(directory/row["filename"]).read_bytes()
        if digest(compressed)!=row["archive_sha256"] or len(compressed)!=row["archive_bytes"]:
            raise ValueError("Archive integrity mismatch "+accession)
        raw=gzip.decompress(compressed)
        if digest(raw)!=row["raw_sha256"]:
            raise ValueError("FASTA integrity mismatch "+accession)
        facts=parse_fasta(raw,accession,row["expected_length"],row["organism"])
        if any(row[k]!=v for k,v in facts.items()):
            raise ValueError("Sequence statistics mismatch "+accession)
    return {"records":len(records),"bases":sum(r["base_count"] for r in records),"failures":len(manifest["failures"])}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--directory",type=Path,default=DEFAULT)
    sub=parser.add_subparsers(dest="command",required=True)
    dl=sub.add_parser("download")
    dl.add_argument("--input",type=Path)
    sub.add_parser("verify")
    args=parser.parse_args()
    if args.command=="download":
        rows=read_json(args.input or args.directory/"requests.json")
        result=download(rows,args.directory)
        print(json.dumps(verify(args.directory)))
        return 1 if result["failures"] else 0
    print(json.dumps(verify(args.directory)))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
