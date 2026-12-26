"""Seal the protocol before any external catalogue is fitted:   python freeze.py            the first entry of FREEZE.json, never over another one
                                                              python freeze.py --check    what changed since the last entry
                                                              python freeze.py --again    a new entry after a change explained in section 9"""
import json
import sys
import time

from common import PACKAGE, SEAL, environment, state, write_json

if __name__ == "__main__":
    now, seals = state(), json.loads(SEAL.read_text(encoding="utf-8"))["seals"] if SEAL.exists() else []
    if "--check" in sys.argv:
        if not seals:
            sys.exit("there is no seal")
        changed = [name for name in sorted(set(now) | set(seals[-1]["sha256"])) if now.get(name) != seals[-1]["sha256"].get(name)]
        print("frozen", ", ".join(seal["utc"] for seal in seals), "- unchanged" if not changed else f"- DIFFERS: {changed}")
        sys.exit(bool(changed))
    if seals and "--again" not in sys.argv:
        sys.exit("FREEZE.json exists already; a later change is explained in section 9 of the protocol and sealed with --again")
    if seals and "None yet." in (PACKAGE / "PROTOCOL.md").read_text(encoding="utf-8").split("\n## 9. ")[1]:
        sys.exit("write the change and its reason in section 9 of the protocol first")
    write_json(SEAL, {"seals": seals + [{"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "environment": environment(), "sha256": now}]})
    print("frozen", len(now), "files")
