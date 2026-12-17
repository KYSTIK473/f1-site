"""Convert the pinned F1DB CSV release to the offline package format."""

import argparse
import gzip
import json
import urllib.request
from collections import Counter
from pathlib import Path

from .handler import BASE_RELEASE, RELEASES, convert


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", choices=RELEASES, default=BASE_RELEASE)
    parser.add_argument("--zip", type=Path, help="Existing unmodified F1DB zip (otherwise download).")
    parser.add_argument("--years", default="1950,2013,2024", help="Comma-separated years or all")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    url = f"https://github.com/f1db/f1db/releases/download/{args.release}/f1db-csv.zip"
    last_year = int(args.release[1:5])
    available = set(range(1950, last_year + 1))
    years = available if args.years == "all" else {int(y) for y in args.years.split(",")}
    if not years or not years <= available:
        parser.error(f"F1DB {args.release} covers 1950 through {last_year}")
    data = args.zip.read_bytes() if args.zip else urllib.request.urlopen(url, timeout=90).read()
    pkg, omissions = convert(data, years, args.release)
    payload = json.dumps(pkg, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    with (
        args.output.open("wb") as handle,
        gzip.GzipFile(fileobj=handle, filename="", mode="wb", mtime=0) as zipped,
    ):
        zipped.write(payload)
    counts = Counter({k: len(v) for k, v in pkg.items() if isinstance(v, list)})
    counts["results"] = sum(len(s["results"]) for s in pkg["sessions"])
    print(json.dumps({"counts": counts, "omissions": omissions}, indent=2))
