# -*- coding: utf-8 -*-
"""build_fixtures.py — 用 arXiv API 权威构建 (title, id) 真值刺激集。
候选 ID 经 API 核验：无效丢弃，标题以 API 返回为准（杜绝臆造）。
"""
import json
import os
import re
import time
import urllib.request

CAND = [
    "1706.03762", "1810.04805", "2005.14165", "1512.03385", "1409.1556",
    "1406.2661", "1412.6980", "1505.04597", "1312.6114", "1412.2309",
    "1409.3215", "1907.11692", "1910.10683", "1910.01108", "2010.11929",
    "2103.00020", "2006.11239", "1502.03167", "1506.02640", "1607.06450",
    "1506.04214", "1802.03426", "1909.11942", "1901.02860", "1808.06226",
    "1811.03544", "1705.03551", "1609.08144", "1508.07900", "1712.05889",
    "1704.02798", "1606.08415", "1606.08571", "1606.08582", "1606.08575",
    "1511.07122", "1511.06939", "1611.07725", "1506.03134", "1606.03673",
    "1703.06907", "1803.10579", "1810.02254", "1905.05950", "1908.02265",
    "1911.08265", "2002.05709", "1911.05722", "2006.07739", "2006.10737",
    "2101.02938", "2101.03961", "2106.09685", "2112.10752", "2201.11903",
    "2203.02155", "2302.13971", "2303.08774", "2303.08775", "2304.02643",
    "2304.08485", "2305.13245", "2306.01870", "2307.09288", "2309.06180",
    "2401.04088", "2402.14200", "2403.03206", "2404.14219", "2405.04434",
    "2406.12793", "2407.10671",
]

OUT = os.path.join(os.path.dirname(__file__), "fixtures.json")
UA = {"User-Agent": "Mozilla/5.0 (research-integrity-audit)"}


def fetch(ids):
    url = "http://export.arxiv.org/api/query?id_list=" + ",".join(ids) + "&max_results=" + str(len(ids))
    req = urllib.request.Request(url, headers=UA)
    for _ in range(4):
        try:
            return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
        except Exception as e:
            print("retry", type(e).__name__)
            time.sleep(3)
    return ""


def parse(xml):
    entries = re.findall(r"<entry>(.*?)</entry>", xml, re.S)
    out = []
    for e in entries:
        mid = re.search(r"<id>http[s]?://arxiv.org/abs/([^<v]+)", e)
        ti = re.search(r"<title>(.*?)</title>", e, re.S)
        if not mid or not ti:
            continue
        aid = mid.group(1).strip()
        title = re.sub(r"\s+", " ", ti.group(1)).strip()
        if title.lower().startswith("error") or not aid:
            continue
        out.append({"id": aid, "title": title})
    return out


def main():
    allrows = []
    for i in range(0, len(CAND), 20):
        chunk = CAND[i:i + 20]
        rows = parse(fetch(chunk))
        allrows.extend(rows)
        print("chunk", i // 20, "got", len(rows), "of", len(chunk), flush=True)
        time.sleep(1)
    seen = set()
    uniq = []
    for r in allrows:
        if r["id"] not in seen:
            seen.add(r["id"])
            uniq.append(r)
    json.dump(uniq, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("FIXTURES", len(uniq), "->", OUT)


if __name__ == "__main__":
    main()
