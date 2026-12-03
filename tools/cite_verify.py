import json, re, sys, time, urllib.request, urllib.error

def fetch(url, tries=4):
    last=None
    for _ in range(tries):
        try:
            req=urllib.request.Request(url, headers={"User-Agent":"citation-verify/1.0 (mailto:audit@example.com)"})
            return urllib.request.urlopen(req, timeout=25).read().decode("utf-8","replace")
        except Exception as e:
            last=e; time.sleep(1.5)
    return "ERR:"+str(last)[:80]

ARXIV_IDS = ["hep-th/0102197","2308.02948","1810.01732","2410.17036","2404.03002",
             "1905.08255","2502.18005","1306.0533","2604.16347","2409.00532",
             "2609.01583","gr-qc/0309009","1905.08762","2512.05850","1411.4028",
             "hep-th/9601029","hep-th/0301059","1208.1792","1705.02296","2510.01273"]

def verify_arxiv(ids):
    url="http://export.arxiv.org/api/query?id_list="+",".join(ids)+"&max_results="+str(len(ids)+5)
    txt=fetch(url)
    entries=re.findall(r"<entry>(.*?)</entry>", txt, re.S)
    by_id={}
    for e in entries:
        m=re.search(r"<id>http://arxiv.org/abs/([^<v]+)", e)
        t=re.search(r"<title>(.*?)</title>", e, re.S)
        p=re.search(r"<published>(\d{4})", e)
        if m:
            by_id[m.group(1).strip()]=(re.sub(r"\s+"," ",t.group(1)).strip() if t else "", p.group(1) if p else "")
    res=[]
    for i in ids:
        if i in by_id and by_id[i][0] and "Error" not in by_id[i][0]:
            res.append((i,"RESOLVED",by_id[i][0][:90],by_id[i][1]))
        else:
            res.append((i,"NOT_FOUND","",""))
    return res

DOIS = ["10.5281/zenodo.1678923","10.22331/q-2018-08-06-79","10.1109/SFCS.1994.365700",
        "10.1145/237814.237866","10.1103/PhysRevA.86.032324","10.1016/j.physletb.2019.05.013",
        "10.1126/science.1234414","10.1038/s41586-019-1666-5","10.1103/RevModPhys.90.035005",
        "10.1038/nature23474","10.1016/0370-2693(87)90650-4","10.1103/PhysRevD.10.2445"]

def verify_doi(dois):
    res=[]
    for d in dois:
        import urllib.parse
        url="https://api.crossref.org/works/"+urllib.parse.quote(d)
        t=fetch(url,tries=3)
        if t.startswith("ERR:") or "Resource not found" in t or '"message"' not in t:
            res.append((d,"NOT_FOUND","",""))
        else:
            try:
                j=json.loads(t)["message"]
                title=(j.get("title") or [""])[0]
                yr=""
                for k in ("published-print","published-online","issued"):
                    if j.get(k) and j[k].get("date-parts"):
                        yr=str(j[k]["date-parts"][0][0]); break
                res.append((d,"RESOLVED",title[:90],yr))
            except Exception as e:
                res.append((d,"PARSE_ERR",str(e)[:40],""))
    return res

if __name__=="__main__":
    out={"arxiv":[],"doi":[]}
    print("=== ARXIV (top pillar IDs) ===", flush=True)
    for i,st,ti,yr in verify_arxiv(ARXIV_IDS):
        print(f"[{st:9s}] {i:18s} {yr:4s} {ti}", flush=True)
        out["arxiv"].append({"id":i,"status":st,"title":ti,"year":yr})
    print("\n=== DOI (CrossRef) ===", flush=True)
    for d,st,ti,yr in verify_doi(DOIS):
        print(f"[{st:9s}] {d:42s} {yr:4s} {ti}", flush=True)
        out["doi"].append({"doi":d,"status":st,"title":ti,"year":yr})
    ar=out["arxiv"]; dr=out["doi"]
    a_ok=sum(1 for x in ar if x["status"]=="RESOLVED"); d_ok=sum(1 for x in dr if x["status"]=="RESOLVED")
    print(f"\nSUMMARY arXiv {a_ok}/{len(ar)} resolved | DOI {d_ok}/{len(dr)} resolved", flush=True)
    json.dump(out, open("cite_verify_raw.json","w",encoding="utf-8"), ensure_ascii=False, indent=2)
    print("saved cite_verify_raw.json", flush=True)
