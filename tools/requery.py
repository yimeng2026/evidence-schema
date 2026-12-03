import json, re, time, urllib.request, urllib.error
s=json.load(open("full_scan.json",encoding="utf-8"))
axcnt=json.load(open("all_refs.json",encoding="utf-8"))["arxiv"]
nf=[x[0] for x in s["arxiv"]["not_found_ids"]]
UA={"User-Agent":"requery/1.0 (mailto:audit@example.com)"}
def one(i):
    u="http://export.arxiv.org/api/query?id_list="+urllib.parse.quote(i) if False else "http://export.arxiv.org/api/query?id_list="+i
    for _ in range(3):
        try:
            t=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=20).read().decode("utf-8","replace")
            ent=re.findall(r"<entry>(.*?)</entry>",t,re.S)
            if ent and "arxiv.org/api/errors" not in ent[0]:
                m=re.search(r"<title>(.*?)</title>",ent[0],re.S)
                return ("RESOLVED", re.sub(r"\s+"," ",m.group(1)).strip()[:80] if m else "")
            return ("NOT_FOUND","")
        except Exception as e:
            time.sleep(1.2); last=e
    return ("NETERR",str(last)[:40])
import urllib.parse
resolved_was_batchfn=[]; confirmed_bad=[]; neterr=[]
START=time.time(); BUDGET=300
for i in nf:
    if time.time()-START>BUDGET: 
        neterr.append((i,"TIMEOUT_BUDGET")); continue
    st,ti=one(i)
    if st=="RESOLVED": resolved_was_batchfn.append((i,ti))
    elif st=="NOT_FOUND": confirmed_bad.append((i,axcnt.get(i,1)))
    else: neterr.append((i,ti))
    time.sleep(0.25)
print(f"re-queried {len(nf)}: batch false-negative(其实存在)={len(resolved_was_batchfn)}  CONFIRMED_BAD={len(confirmed_bad)}  neterr={len(neterr)}")
print("CONFIRMED BAD arXiv IDs (cited-but-nonexistent), by freq:")
for i,c in sorted(confirmed_bad,key=lambda x:-x[1])[:40]: print(f"  {c}x  {i}")
json.dump({"confirmed_bad":confirmed_bad,"batch_false_negative":len(resolved_was_batchfn),
           "neterr_unchecked":len(neterr),
           "true_resolved":s["arxiv"]["resolved"]+len(resolved_was_batchfn),
           "arxiv_distinct":s["arxiv"]["distinct"]},
          open("arxiv_recheck.json","w",encoding="utf-8"),ensure_ascii=False,indent=2)
print("saved arxiv_recheck.json")
