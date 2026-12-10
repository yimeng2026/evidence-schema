"""Verify committed numeric artifacts against reports/provenance.json.

Checks (deterministic, no network):
  * every artifact listed exists at the recorded path
  * its sha256 matches the index (drift = fail)
  * every entry carries the provenance 4-tuple (commit, sha256, method, scope)
  * no registry case cites a count that is absent from any artifact unless tagged
    hand-authored

Usage:
  python tools/provenance_check.py            # check
  python tools/provenance_check.py --recount  # additionally re-derive TOE-SYLVA markers
                                              # from the pinned commit and diff (needs network)
"""
import argparse
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDX = os.path.join(ROOT, "reports", "provenance.json")
REQUIRED = ["id", "path", "sha256", "subject", "commit", "method", "scope", "generated_on"]


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check():
    if not os.path.exists(IDX):
        print("FAIL: reports/provenance.json missing")
        return 1
    idx = json.load(open(IDX, encoding="utf-8"))
    errs = []
    for a in idx.get("artifacts", []):
        for k in REQUIRED:
            if not a.get(k):
                errs.append("%s: missing provenance field %s" % (a.get("id", "?"), k))
        p = os.path.join(ROOT, a["path"].replace("/", os.sep))
        if not os.path.exists(p):
            errs.append("%s: artifact file absent: %s" % (a["id"], a["path"]))
            continue
        got = sha256_file(p)
        if got != a["sha256"]:
            errs.append("%s: sha256 drift\n      index: %s\n      file : %s" % (a["id"], a["sha256"], got))
        else:
            print("ok   %-26s %s" % (a["id"], got[:16]))
    reg = os.path.join(ROOT, "registry", "reference-positive-cases.json")
    if os.path.exists(reg):
        blob = open(reg, encoding="utf-8").read()
        pinned = set()
        for a in idx.get("artifacts", []):
            q = os.path.join(ROOT, a["path"].replace("/", os.sep))
            if os.path.exists(q):
                pinned.update(re.findall(r"\b\d{3,}(?:,\d{3})*\b", open(q, encoding="utf-8").read()))
        flagged = []
        for m in re.finditer(r"([A-Za-z_]+)\s*(?:=|:)\s*(\d{4,})", blob):
            if m.group(2).replace(",", "") not in pinned and "hand" not in m.group(1).lower():
                flagged.append(m.group(0))
        if flagged:
            print("note %d numeric assignments in registry not found in pinned artifacts "
                  "(tag them hand-authored):" % len(flagged))
            for f in flagged[:8]:
                print("      ", f)
    if errs:
        print("\nFAIL (%d):" % len(errs))
        for e in errs:
            print("  -", e)
        return 1
    print("\nPASS: all pinned artifacts match their recorded sha256 and carry the 4-tuple")
    return 0


def recount():
    from urllib.request import urlopen
    import io
    import tarfile
    url = ("https://codeload.github.com/yimeng2026/TOE-SYLVA/tarball/"
           "dfc8b037475d0487c2966b3afd03f0c473cb9f10")
    print("downloading pinned tarball ...")
    blob = urlopen(url, timeout=600).read()
    print("bytes:", len(blob), "sha256:", hashlib.sha256(blob).hexdigest())
    PAT = {"sorry": r"\bsorry\b", "admit": r"\badmit\b",
           "axiom_decl": r"^\s*(?:private\s+|protected\s+)?axiom\s+[A-Za-z_(]",
           "native_decide": r"\bnative_decide\b"}
    rx = {k: re.compile(v, re.M) for k, v in PAT.items()}

    def code_only(t):
        out, depth = [], 0
        for raw in t.replace("\r\n", "\n").split("\n"):
            buf, i = [], 0
            while i < len(raw):
                if depth:
                    if raw.startswith("/-", i):
                        depth += 1; i += 2; continue
                    if raw.startswith("-/", i):
                        depth -= 1; i += 2; continue
                    i += 1; continue
                if raw.startswith("/-", i):
                    depth += 1; i += 2; continue
                if raw.startswith("--", i):
                    break
                if raw[i] == '"':
                    j = raw.find('"', i + 1)
                    if j == -1:
                        break
                    i = j + 1; continue
                buf.append(raw[i]); i += 1
            out.append("".join(buf))
        return "\n".join(out)

    tf = tarfile.open(fileobj=io.BytesIO(blob))
    n = 0
    tot = {k: 0 for k in rx}
    for m in tf.getmembers():
        if not m.isfile() or not m.name.endswith(".lean") or m.size > 2_000_000:
            continue
        n += 1
        t = tf.extractfile(m).read().decode("utf-8", "replace")
        c = code_only(t)
        for k, r in rx.items():
            tot[k] += len(r.findall(c))
    print("lean files:", n, "| code-region markers:", tot)
    ref = json.load(open(os.path.join(ROOT, "reports", "toe-sylva-markers-dfc8b03747.json"),
                         encoding="utf-8"))
    drift = []
    for k in ("sorry", "admit", "native_decide"):
        if ref["code_region"].get(k) != tot.get(k):
            drift.append((k, ref["code_region"].get(k), tot.get(k)))
    if ref["lean_files"] != n:
        drift.append(("lean_files", ref["lean_files"], n))
    if drift:
        print("DRIFT vs committed artifact:")
        for d in drift:
            print("   %-14s committed=%s recomputed=%s" % d)
        return 1
    print("recount agrees with the committed artifact")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--recount", action="store_true")
    a = ap.parse_args()
    sys.exit(check() or (recount() if a.recount else 0))
