"""Lossless copies of the external catalogues that fit in a Git repository.

Standard library only. Run with ``python -I -X utf8``. Every original file is compressed on its own (xz) and keeps, in the
manifest of its catalogue, the address and time of the download and the size and SHA-256 of the original bytes.

    python -I -X utf8 package_catalogs.py pack       data/raw/catalogs       ->  research-data/catalogs
    python -I -X utf8 package_catalogs.py verify     every packed file opens to the bytes in the manifest
    python -I -X utf8 package_catalogs.py restore    research-data/catalogs  ->  data/raw/catalogs

The copies keep the terms of their providers; see the README of each catalogue.
"""
import argparse
import concurrent.futures
import hashlib
import json
import lzma
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
RAW, PACKED = ROOT / "data" / "raw" / "catalogs", ROOT / "research-data" / "catalogs"
SOURCES = ("scsn-hs2011", "scsn-gc2025", "scedc-qtm", "comcat-global", "geonet-nz")
LARGEST = 50_000_000                                   # GitHub warns above 50 MB and refuses files above 100 MB
WORKERS = 6


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def compress(data):
    size = max(1 << 20, min(1 << 26, 1 << len(data).bit_length()))
    chain = [{"id": lzma.FILTER_LZMA2, "preset": 9 | lzma.PRESET_EXTREME, "dict_size": size, "lc": 4, "lp": 0, "pb": 0}]
    return lzma.compress(data, format=lzma.FORMAT_XZ, check=lzma.CHECK_SHA256, filters=chain)


def pack_file(source, record):
    data = (RAW / source / record["file"]).read_bytes()
    if len(data) != record["bytes"] or sha256(data) != record["sha256"]:
        raise ValueError(f"{source}/{record['file']} differs from its receipt")
    packed, name = compress(data), record["file"] + ".xz"
    if len(packed) > LARGEST:
        raise ValueError(f"{source}/{name}: {len(packed)} bytes is too large for one file")
    if lzma.decompress(packed) != data:
        raise ValueError(f"{source}/{name} does not open to the original")
    (PACKED / source / name).write_bytes(packed)
    return {**record, "packed": {"file": name, "bytes": len(packed), "sha256": sha256(packed)}}


def open_packed(source, record):
    packed = (PACKED / source / record["packed"]["file"]).read_bytes()
    if len(packed) != record["packed"]["bytes"] or sha256(packed) != record["packed"]["sha256"]:
        raise ValueError(f"{source}/{record['packed']['file']} differs from the manifest")
    data = lzma.decompress(packed)
    if len(data) != record["bytes"] or sha256(data) != record["sha256"]:
        raise ValueError(f"{source}/{record['file']}: the restored bytes differ from the original")
    return data


def verify_file(source, record):
    open_packed(source, record)
    return record["bytes"], record["packed"]["bytes"]


def restore_file(source, record):
    target = RAW / source / record["file"]
    data = open_packed(source, record)
    if target.exists():
        if target.read_bytes() != data:
            raise ValueError(f"{target} exists with other contents; nothing replaced")
        return 0
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return 1


def write_json(path, body):
    path.write_text(json.dumps(body, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("pack", "verify", "restore"))
    parser.add_argument("--source", action="append", choices=SOURCES)
    options = parser.parse_args()
    sources = options.source or SOURCES
    with concurrent.futures.ProcessPoolExecutor(WORKERS) as pool:
        if options.action == "pack":
            receipts = {s: json.loads((RAW / s / "RECEIPT.json").read_text(encoding="utf-8")) for s in sources}
            for source in sources:
                (PACKED / source).mkdir(parents=True, exist_ok=True)
            tasks = {(s, k): pool.submit(pack_file, s, r) for s in sources
                     for k, r in sorted(enumerate(receipts[s]["files"]), key=lambda item: -item[1]["bytes"])}
            for source in sources:
                receipt = receipts[source]
                files = [tasks[source, k].result() for k in range(len(receipt["files"]))]
                write_json(PACKED / source / "manifest.json", {
                    "schema": "packed-external-catalogue/1",
                    **{k: receipt[k] for k in ("source", "title", "provider", "terms", "terms_url", "cite", "format_note", "query")},
                    "changes": "none; every file is the provider's file, compressed without loss",
                    "original_bytes": sum(f["bytes"] for f in files), "packed_bytes": sum(f["packed"]["bytes"] for f in files),
                    "files": files})
                print(f"{source}: {len(files)} files, {sum(f['bytes'] for f in files)} -> {sum(f['packed']['bytes'] for f in files)} "
                      f"bytes, largest {max(f['packed']['bytes'] for f in files)}", flush=True)
            return 0
        work = verify_file if options.action == "verify" else restore_file
        for source in sources:
            manifest = json.loads((PACKED / source / "manifest.json").read_text(encoding="utf-8"))
            done = list(pool.map(work, [source] * len(manifest["files"]), manifest["files"]))
            if options.action == "verify":
                extra = {p.name for p in (PACKED / source).iterdir()} - {"README.md", "manifest.json"} - {f["packed"]["file"] for f in manifest["files"]}
                if extra:
                    raise ValueError(f"{source}: files outside the manifest: {sorted(extra)}")
                print(f"{source}: {len(done)} files verified, {sum(a for a, _ in done)} original bytes, {sum(b for _, b in done)} packed", flush=True)
            else:
                receipt = {k: v for k, v in manifest.items() if k not in ("schema", "changes", "original_bytes", "packed_bytes", "files")}
                path = RAW / source / "RECEIPT.json"
                if not path.exists():
                    write_json(path, {"schema": "external-catalogue-receipt/1", **receipt, "total_bytes": manifest["original_bytes"],
                                      "files": [{k: v for k, v in f.items() if k != "packed"} for f in manifest["files"]]})
                print(f"{source}: {sum(done)} files restored, {len(done) - sum(done)} already present", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
