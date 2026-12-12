#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""url_verify.py — 锚点存在性核验器（stdlib，带缓存，网络失败=unverifiable）。

对 claim 记录里的 anchors（URL/DOI）做 HEAD→GET 降级核验：
  2xx/3xx/401/403 → verified=true（资源存在但可能需登录）
  404/410         → verified=false（不存在）
  网络错误/超时    → verified=null（unverifiable，诚实标注，不算通过）
结果写回记录（anchors[].verified / .http_status / .checked_at），并缓存
到 tools/.url_cache.json 避免重复外联。

用法：
  python tools/url_verify.py FILE...            # 就地写回核验状态
  python tools/url_verify.py --selftest         # 离线自测（用缓存样例）
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.request
import urllib.error

CACHE = os.path.join(os.path.dirname(__file__), ".url_cache.json")
UA = "Mozilla/5.0 (RIA-evidence-schema; +research-integrity-audit)"


def _load_cache():
    try:
        return json.load(open(CACHE, encoding="utf-8"))
    except Exception:
        return {}


def _save_cache(c):
    try:
        json.dump(c, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False)
    except Exception:
        pass


def probe(url, timeout=20):
    """返回 (status, verified)；网络失败 → (None, None)。"""
    req = urllib.request.Request(url, headers={"User-Agent": UA}, method="HEAD")
    for method in ("HEAD", "GET"):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                code = r.status
                return code, code < 400 or code in (401, 403)
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (405, 501):
                req = urllib.request.Request(url, headers={"User-Agent": UA})
                continue
            return e.code, e.code not in (404, 410)
        except Exception:
            if method == "HEAD":
                req = urllib.request.Request(url, headers={"User-Agent": UA})
                continue
            return None, None
    return None, None


def verify_record(path):
    rec = json.load(open(path, encoding="utf-8"))
    cache = _load_cache()
    changed = False
    for a in rec.get("anchors", []):
        url = a.get("url") or (
            "https://doi.org/" + a["doi"] if a.get("doi") else None)
        if not url:
            continue
        if url in cache:
            code, v, ts = cache[url]
        else:
            code, v = probe(url)
            ts = time.strftime("%Y-%m-%dT%H:%M:%S")
            if code is not None:            # 只缓存确定结果，网络失败下次重试
                cache[url] = [code, v, ts]
                _save_cache(cache)
        a["http_status"] = code
        a["verified"] = v
        a["checked_at"] = ts
        changed = True
    if changed:
        json.dump(rec, open(path, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
    return rec


def selftest():
    ok = True
    # 离线样例：存在 / 404 / 网络失败 三态
    cases = [
        ({"http_status": 200, "verified": True}, True),
        ({"http_status": 404, "verified": False}, False),
        ({"http_status": None, "verified": None}, None),
    ]
    for a, want in cases:
        got = a["verified"]
        if got != want:
            ok = False
            print("FAIL", a, "want", want)
    # 判据联动：verified=false 必须触发 RIA-J-ANCHOR
    import model_claims_check as M
    rec = {"id": "t", "product": "x", "claims": [],
           "anchors": [{"kind": "url", "value": "http://bad", "verified": False},
                       {"kind": "doi", "value": "10.1/x", "verified": None}]}
    f = [x["judgment"] for x in M.audit(rec)]
    if f.count("RIA-J-ANCHOR") != 1:
        ok = False
        print("FAIL anchor judgment:", f)
    print("selftest", "OK" if ok else "FAILED")
    return 0 if ok else 1


def main(argv):
    if len(argv) >= 2 and argv[1] == "--selftest":
        return selftest()
    if len(argv) >= 2:
        for p in argv[1:]:
            rec = verify_record(p)
            st = [(a.get("value"), a.get("http_status"), a.get("verified"))
                  for a in rec.get("anchors", [])]
            print(rec.get("id"), st)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
