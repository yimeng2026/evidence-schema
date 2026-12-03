import json, re, time, urllib.request, urllib.error
s=json.load(open("full_scan.json",encoding="utf-8"))
axcnt=json.load(open("all_refs.json",encoding="utf-8"))["arxiv"]
nf=[x[0] for x in s["arxiv"]["not_found_ids"]]  # 156 candidates from batch
UA={"User-Agent":"converge/1.0 (mailto:audit@example.com)"}
STATE="arxiv_converge_state.json"
try: st=json.load(open(STATE,encoding="utf-8"))
except Exception: st={"resolved":[],"bad":[],"err":[]}
done={x[0] for x in st["resolved"]}|{x[0] for x in st["bad"]}|set(st["err"])
# retry previously-err too: remove them from done so they get re-checked
done=done-set(st["err"])
st["err"]=[]  # re-check last pass's unresolved this run
def one(i):
    u="http://export.arxiv.org/api/query?id_list="+i
    for _ in range(5):
        try:
            t=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=20).read().decode("utf-8","replace")
            ent=re.findall(r"<entry>(.*?)</entry>",t,re.S)
            if ent and "arxiv.org/api/errors" not in ent[0]:
                m=re.search(r"<title>(.*?)</title>",ent[0],re.S)
                return "RESOLVED", re.sub(r"\s+"," ",m.group(1)).strip()[:90]
            return "BAD",""
        except Exception as e:
            time.sleep(2.0); last=e
    return "ERR",str(last)[:30]
BUDGET=300; START=time.time()
for i in nf:
    if i in done: continue
    if time.time()-START>BUDGET: break
    k,ti=one(i)
    if k=="RESOLVED": st["resolved"].append([i,ti])
    elif k=="BAD": st["bad"].append([i,axcnt.get(i,1)])
    else: st["err"].append(i)
    time.sleep(0.4)
    if (len(st["resolved"])+len(st["bad"]))%20==0:
        json.dump(st,open(STATE,"w",encoding="utf-8"),ensure_ascii=False)
json.dump(st,open(STATE,"w",encoding="utf-8"),ensure_ascii=False,indent=2)
print(f"arXiv converge: resolved(recovered)={len(st['resolved'])} CONFIRMED_BAD={len(st['bad'])} still_err={len(st['err'])}")
print("confirmed bad:",st["bad"])
print("STILL_UNCHECKED:",len(st["err"]))
tot=len(axcnt); ok=tot-(len(st['bad'])+len(st['err']))
print(f"distinct={tot} -> at least {ok} resolve, bad<= {len(st['bad'])+len(st['err'])}, rate_floor={ok/tot:.4f}")
