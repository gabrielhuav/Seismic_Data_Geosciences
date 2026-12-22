"""Download the external earthquake catalogues used as test beds.

Standard library only. Run with ``python -I -X utf8``. Every source is written to
a new directory below ``data/raw/catalogs`` (ignored by Git); original bytes are kept
unchanged. A receipt with URL, UTC time, size and SHA-256 accompanies each file.
Nothing here grants redistribution rights: see TERMS in the source table.

    python -I -X utf8 fetch_external_catalogs.py --list
    python -I -X utf8 fetch_external_catalogs.py --source scsn-hs2011 --root <repo>
"""
import argparse
import datetime as dt
import hashlib
import json
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

AGENT = "Mozilla/5.0 (compatible; generic-client)"
MAX_BYTES = 1_000_000_000          # stop and ask before anything larger
PAUSE = 1.5                        # seconds between requests to one service
PER_QUERY = 18_000                 # both services cap a response at 20 000 events

SCEDC = "https://service.scedc.caltech.edu/ftp/"
SOURCES = {
    "scsn-hs2011": {
        "title": "Waveform relocated earthquake catalog for southern California, 1981 to June 2011 (v01)",
        "provider": "Southern California Earthquake Data Center (SCEDC), Caltech",
        "files": [SCEDC + "catalogs/hauksson/Socal_DD/hs_1981_2011_06_comb_K2_A.cat_so_SCSN_v01"],
        "format_note": SCEDC + "catalogs/hauksson/Socal_DD/hs_1981_2011_catalog_v01.format",
        "terms": "No formal licence stated. Citation of the reference and of SCEDC/SCSN requested.",
        "terms_url": "https://scedc.caltech.edu/about/citation.html",
        "cite": ["10.1785/0120120010", "10.7909/C3WD3xH1", "10.7914/SN/CI"],
    },
    "scsn-gc2025": {
        "title": "Relocated SCSN catalog 1981-2025 (GrowClust, 3-D and 1-D solutions, quarry blasts removed)",
        "provider": "Southern California Earthquake Data Center (SCEDC), Caltech",
        "files": [SCEDC + "catalogs/hauksson/Socal_DD/sc_1981_2025_1d_3d_gc_soda_noqb_10_1_SCSN.gc"],
        "format_note": SCEDC + "catalogs/hauksson/Socal_DD/NOTES_hys_1981_2022_rev_A.pdf",
        "terms": "No formal licence stated. Citation of the reference and of SCEDC/SCSN requested.",
        "terms_url": "https://scedc.caltech.edu/about/citation.html",
        "cite": ["10.1785/0120120010", "10.7909/C3WD3xH1", "10.7914/SN/CI"],
    },
    "scedc-qtm": {
        "title": "QTM (quake template matching) seismicity catalog, southern California 2008-2017, 9.5 MAD",
        "provider": "Southern California Earthquake Data Center (SCEDC), Caltech",
        "files": [SCEDC + "QTMcatalog/qtm_final_9.5dev.hypo"],
        "format_note": "https://scedc.caltech.edu/data/qtm-catalog.html",
        "terms": "No formal licence stated. Citation of the reference and of SCEDC/SCSN requested.",
        "terms_url": "https://scedc.caltech.edu/data/qtm-catalog.html",
        "cite": ["10.1126/science.aaw6888", "10.7909/C3WD3xH1", "10.7914/SN/CI"],
    },
    "comcat-global": {
        "title": "ANSS Comprehensive Earthquake Catalog, worldwide, reported M >= 4, 1980-2025",
        "provider": "U.S. Geological Survey",
        "terms": "USGS-produced data are in the U.S. public domain; credit requested. Contributed solutions keep their network attribution.",
        "terms_url": "https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits",
        "cite": ["10.5066/F7MS3QZH"],
        "years": [1980, 2026],
        "count": "https://earthquake.usgs.gov/fdsnws/event/1/count",
        "query": "https://earthquake.usgs.gov/fdsnws/event/1/query",
        "fixed": {"minmagnitude": "4", "eventtype": "earthquake"},
        "names": ["starttime", "endtime"],
        "query_only": {"format": "csv", "orderby": "time-asc"},
    },
    "geonet-nz": {
        "title": "GeoNet Aotearoa New Zealand Earthquake Catalogue, default search box, 1987-2025",
        "provider": "GeoNet, Earth Sciences New Zealand (formerly GNS Science)",
        "terms": "Creative Commons Attribution 3.0 New Zealand; acknowledgement of GeoNet and its sponsors requested.",
        "terms_url": "https://www.geonet.org.nz/policy",
        "cite": ["10.21420/0S8P-TZ38"],
        "years": [1987, 2026],
        "count": "https://quakesearch.geonet.org.nz/count",
        "query": "https://quakesearch.geonet.org.nz/csv",
        "fixed": {"bbox": "163.60840,-49.18170,182.98828,-32.28713"},
        "names": ["startdate", "enddate"],
        "query_only": {},
    },
}


def utc():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def fetch(url, target=None, tries=5):
    """Return (bytes or None, receipt). Stream to target when given."""
    request = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept-Encoding": "identity"})
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(request, timeout=180) as reply:
                size = reply.headers.get("Content-Length")
                if size and int(size) > MAX_BYTES:
                    raise SystemExit(f"{url}: {size} bytes exceeds the 1 GB limit; ask first")
                digest, count, parts = hashlib.sha256(), 0, []
                sink = open(target, "wb") if target else None
                try:
                    while True:
                        block = reply.read(1 << 20)
                        if not block:
                            break
                        digest.update(block)
                        count += len(block)
                        if count > MAX_BYTES:
                            raise SystemExit(f"{url}: more than 1 GB received; ask first")
                        sink.write(block) if sink else parts.append(block)
                finally:
                    if sink:
                        sink.close()
                if size and int(size) != count:
                    raise OSError(f"short read {count} of {size}")
                receipt = {"url": url, "final_url": reply.geturl(), "retrieved_utc": utc(),
                           "status": reply.status, "bytes": count, "sha256": digest.hexdigest(),
                           "last_modified": reply.headers.get("Last-Modified"),
                           "content_type": reply.headers.get("Content-Type")}
                return (None if target else b"".join(parts)), receipt
        except (urllib.error.URLError, OSError) as error:
            code = getattr(error, "code", None)
            if code in (400, 401, 403, 404) or attempt == tries - 1:
                raise
            print(f"  retry {attempt + 1} after {error}", flush=True)
            time.sleep(5 * (attempt + 1))


def windows(source, start, end):
    """Split [start, end) until every window holds at most PER_QUERY events."""
    spec = SOURCES[source]
    first, last = spec["names"]
    fmt = "%Y-%m-%dT%H:%M:%S"
    query = dict(spec["fixed"], **{first: start.strftime(fmt), last: end.strftime(fmt)})
    body, _ = fetch(spec["count"] + "?" + urllib.parse.urlencode(query, safe=",:"))
    text = body.decode("utf-8").strip()
    count = json.loads(text)["count"] if text.startswith("{") else int(text)
    time.sleep(PAUSE)
    if count > PER_QUERY:
        middle = start + (end - start) / 2
        middle = middle.replace(minute=0, second=0, microsecond=0)
        yield from windows(source, start, middle)
        yield from windows(source, middle, end)
    else:
        yield query, count


def run(source, root):
    spec = SOURCES[source]
    final = root / "data" / "raw" / "catalogs" / source
    part = final.with_name(source + ".part")
    if final.exists() or part.exists():
        raise SystemExit(f"{final} or its .part directory already exists; nothing downloaded")
    part.mkdir(parents=True)
    receipts = []
    if "files" in spec:
        for url in spec["files"]:
            name = url.rsplit("/", 1)[1]
            _, receipt = fetch(url, part / name)
            receipts.append(dict(receipt, file=name))
            print(f"{source}: {name} {receipt['bytes']} bytes", flush=True)
    else:
        for year in range(*spec["years"]):
            for query, count in windows(source, dt.datetime(year, 1, 1), dt.datetime(year + 1, 1, 1)):
                stamp = [query[k].replace(":", "").replace("-", "") for k in spec["names"]]
                name = f"{source}_{stamp[0]}_{stamp[1]}.csv"
                url = spec["query"] + "?" + urllib.parse.urlencode(dict(query, **spec["query_only"]), safe=",:")
                _, receipt = fetch(url, part / name)
                receipts.append(dict(receipt, file=name, service_count=count, window=stamp))
                print(f"{source}: {name} count={count} bytes={receipt['bytes']}", flush=True)
                time.sleep(PAUSE)
    manifest = {"schema": "external-catalogue-receipt/1", "source": source,
                **{k: spec[k] for k in ("title", "provider", "terms", "terms_url", "cite")},
                "format_note": spec.get("format_note"), "query": spec.get("fixed"),
                "rights": "this receipt grants no rights; the terms of the provider apply",
                "total_bytes": sum(r["bytes"] for r in receipts), "files": receipts}
    (part / "RECEIPT.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n",
                                       encoding="utf-8", newline="\n")
    part.rename(final)
    print(f"{source}: done, {len(receipts)} files, {manifest['total_bytes']} bytes", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", action="append", choices=sorted(SOURCES))
    parser.add_argument("--root", type=pathlib.Path, default=pathlib.Path(__file__).resolve().parents[3])
    parser.add_argument("--list", action="store_true")
    options = parser.parse_args()
    if options.list or not options.source:
        for name, spec in SOURCES.items():
            print(f"{name}: {spec['title']}")
        return
    if not (options.root / ".git").exists():
        raise SystemExit("--root must be the repository checkout")
    for source in options.source:
        run(source, options.root)


if __name__ == "__main__":
    sys.exit(main())
