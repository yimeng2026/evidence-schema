import glob, os, re, json, time, urllib.request, urllib.parse, urllib.error, collections
from concurrent.futures import ThreadPoolExecutor
root=r"C:\mwtmp\gh\slim"
raw=re.compile(r'10\.\d{4,9}/[^\s"\'<>,;]*')
def clean(d):
    d=d.replace('`','').replace('{','').replace('}','').replace('[','').replace(']','')
    d=re.sub(r'[^\x20-\x7e]+',' ',d).strip().split(' ')[0].rstrip('.,;:)]')
    while d.count('(')>d.count(')'): p=d.rfind('('); d=d[:p].rstrip('.,;:)')
    while d.count(')')>d.count('('): p=d.find(')'); d=d[:p] if p>=0 else d
    return d.strip()
files=(glob.glob(root+r"\framework\*.md")+glob.glob(root+r"\papers\**\*.md",recursive=True)
       +glob.glob(root+r"\papers\**\*.tex",recursive=True)+glob.glob(root+r"\**\*.md",recursive=True)[:4000])
cnt=collections.Counter()
for f in files:
    try: s=open(f,encoding="utf-8",errors="replace").read()
    except: continue
    for m in raw.finditer(s):
        d=clean(m.group(0))
        if re.fullmatch(r'10\.\d{4,9}/\S+', d): cnt[d]+=1

STATE="doi_final_state.json"
try: st=json.load(open(STATE,encoding="utf-8"))
except Exception: st={"resolved":[],"missing":[],"err":[]}
seen={x[0] for x in st["resolved"]}|{x[0] for x in st["missing"]}  # retry err each run
st["err"]=[]
todo=[d for d in sorted(cnt,key=lambda x:-cnt[x]) if d not in seen]
UA={"User-Agent":"doi-final/2.0 (mailto:audit@example.com)"}
def one(d):
    u="https://api.crossref.org/works/"+urllib.parse.quote(d,safe="/().-")
    for _ in range(4):
        try:
            t=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=18).read().decode("utf-8","replace")
            if '"message"' in t:
                j=json.loads(t)["message"]; title=(j.get("title") or [""])[0]
                return (d,True,title[:80])
            return (d,None,"parse")
        except urllib.error.HTTPError as e:
            return (d,False,"") if e.code==404 else (d,None,str(e.code))
        except Exception as e:
            time.sleep(1.5); last=e
    return (d,None,str(last)[:20])
BUDGET=300; START=time.time(); processed=0
with ThreadPoolExecutor(max_workers=6) as ex:
    futs=[ex.submit(one,d) for d in todo]
    for d,f in zip(todo,futs):
        if time.time()-START>BUDGET:
            f.cancel(); st["err"].append(d); continue
        try:
            dd,ok,title=f.result(); processed+=1
            if ok is True: st["resolved"].append([dd,cnt[dd],title])
            elif ok is False: st["missing"].append([dd,cnt[dd]])
            else: st["err"].append(dd)
        except Exception: st["err"].append(d)
        if processed%40==0: json.dump(st,open(STATE,"w",encoding="utf-8"),ensure_ascii=False)
json.dump(st,open(STATE,"w",encoding="utf-8"),ensure_ascii=False,indent=2)
print(f"DOI state: resolved={len(st['resolved'])} missing404={len(st['missing'])} err={len(st['err'])} (wellformed={len(cnt)})")
print("top missing (freq):",sorted(st["missing"],key=lambda x:-x[1])[:20])
