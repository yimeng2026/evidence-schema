"""Verify committed numeric artifacts against reports/provenance.json.

Checks (deterministic, no network):
  * every artifact listed exists at the recorded path
  * its sha256 matches the index (drift = fail)
  * every entry carries the provenance 4-tuple (commit, sha256, method, scope)

Usage:
  python tools/provenance_check.py            # offline check
  python tools/provenance_check.py --recount  # additionally re-derive the TOE-SYLVA markers
                                              # from the pinned commit and diff (needs network)
"""
import argparse
import hashlib
import io
import json
import os
import re
import sys
import tarfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDX = os.path.join(ROOT, "reports", "provenance.json")
REQUIRED = ["id", "path", "sha256", "subject", "commit", "method", "scope", "generated_on"]

# codeload serves archives under /tar.gz/<ref>; /tarball/<ref> returns 404.
ARCHIVE_URLS = [
    "https://codeload.github.com/{repo}/tar.gz/{commit}",
    "https://api.github.com/repos/{repo}/tarball/{commit}",
    "https://github.com/{repo}/archive/{commit}.tar.gz",
]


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
    if errs:
        print("\nFAIL (%d):" % len(errs))
        for e in errs:
            print("  -", e)
        return 1
    print("\nPASS: all pinned artifacts match their recorded sha256 and carry the 4-tuple")
    return 0


def _code_only(t):
    """Strip line comments, block comments and string bodies; keep line structure."""
    out, depth = [], 0
    for raw in t.replace("\r\n", "\n").split("\n"):
        buf, i = [], 0
        while i < len(raw):
            if depth:
                if raw.startswith("/-", i):
                    depth += 1
                    i += 2
                    continue
                if raw.startswith("-/", i):
                    depth -= 1
                    i += 2
                    continue
                i += 1
                continue
            if raw.startswith("/-", i):
                depth += 1
                i += 2
                continue
            if raw.startswith("--", i):
                break
            if raw[i] == '"':
                j = raw.find('"', i + 1)
                if j == -1:
                    break
                i = j + 1
                continue
            buf.append(raw[i])
            i += 1
        out.append("".join(buf))
    return "\n".join(out)


def fetch_archive(repo, commit):
    import urllib.request
    last = None
    for tpl in ARCHIVE_URLS:
        url = tpl.format(repo=repo, commit=commit)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "provenance-check"})
            blob = urllib.request.urlopen(req, timeout=900).read()
            if blob[:2] == b"PK" or blob[:4] == b"\x1f\x8b\x08\x00":
                print("downloaded %s (%d bytes)" % (url.split("/")[2], len(blob)))
                return blob
            last = "not an archive: %s" % url
        except Exception as e:  # noqa: BLE001
            last = "%s on %s" % (type(e).__name__, url)
            print("   try failed:", last)
    raise SystemExit("all archive URLs failed; last: %s" % last)


def recount():
    PAT = {"sorry": r"\bsorry\b", "admit": r"\badmit\b",
           "axiom_decl": r"^\s*(?:private\s+|protected\s+)?axiom\s+[A-Za-z_(]",
           "opaque_decl": r"^\s*opaque\s+[A-Za-z_(]",
           "native_decide": r"\bnative_decide\b"}
    rx = {k: re.compile(v, re.M) for k, v in PAT.items()}
    art_path = os.path.join(ROOT, "reports", "toe-sylva-markers-dfc8b03747.json")
    if not os.path.exists(art_path):
        print("FAIL: pinned artifact absent")
        return 1
    ref = json.load(open(art_path, encoding="utf-8"))
    repo = ref["subject"]
    commit = ref["commit"]

    blob = fetch_archive(repo, commit)
    print("archive sha256 (informational; GitHub regenerates archives per endpoint): %s"
          % hashlib.sha256(blob).hexdigest())
    tf = tarfile.open(fileobj=io.BytesIO(blob))
    rows = []
    for m in tf.getmembers():
        if not m.isfile():
            continue
        rel = m.name.split("/", 1)[-1] if "/" in m.name else m.name
        rows.append((rel, hashlib.sha256(tf.extractfile(m).read()).hexdigest()))
    rows.sort()
    root = hashlib.sha256("\n".join("%s\x00%s" % (p, h) for p, h in rows).encode("utf-8")).hexdigest()
    want = (ref.get("content_anchor") or {}).get("value")
    print("manifest root recorded: %s" % want)
    print("manifest root fetched : %s  (%d files)" % (root, len(rows)))
    if want and root != want:
        print("FAIL: content does not match the pinned manifest root")
        return 1

    n = 0
    tot = {k: 0 for k in rx}
    for m in tf.getmembers():
        if not m.isfile() or not m.name.endswith(".lean") or m.size > 2_000_000:
            continue
        n += 1
        t = tf.extractfile(m).read().decode("utf-8", "replace")
        c = _code_only(t)
        for k, r in rx.items():
            tot[k] += len(r.findall(c))
    print("lean files: %d | code-region markers: %s" % (n, tot))

    ref_cr = ref["markers"]["code_region"]
    drift = []
    for k in PAT:
        if ref_cr.get(k) != tot.get(k):
            drift.append((k, ref_cr.get(k), tot.get(k)))
    scope_n = ref["scope"].get("lean_files_le_2mb", ref["scope"].get("lean_files"))
    if scope_n != n:
        drift.append(("lean_files<=2MB", scope_n, n))
    if drift:
        print("DRIFT vs committed artifact:")
        for d in drift:
            print("   %-14s committed=%s recomputed=%s" % d)
        return 1
    print("recount agrees with the committed artifact (and the pinned digest matched)")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--recount", action="store_true")
    a = ap.parse_args()
    sys.exit(check() or (recount() if a.recount else 0))
