import json, re, time, urllib.request, urllib.parse, urllib.error, threading
from concurrent.futures import ThreadPoolExecutor

data=json.load(open("all_refs.json",encoding="utf-8"))
ax=dict(data["arxiv"]); doi=dict(data["doi"])

UA={"User-Agent":"ref-integrity-scan/1.0 (mailto:audit@example.com)"}
START=time.time()
AX_DEADLINE=200   # seconds budget for arXiv pass
DOI_DEADLINE=430  # seconds budget for DOI pass

def fetch(url, timeout=25, tries=3):
    for _ in range(tries):
        try:
            r=urllib.request.Request(url,headers=UA)
            return urllib.request.urlopen(r,timeout=timeout).read().decode("utf-8","replace"), 200
        except urllib.error.HTTPError as e:
            return "", e.code
        except Exception as e:
            time.sleep(1.0); last=e
    return "ERR:"+str(last)[:60], -1

def norm_abs(x):
    # base id w/o version
    x=x.strip().lower()
    x=re.sub(r"v\d+$","",x)
    return x

def arxiv_scan():
    ids=list(ax.keys())
    ids.sort(key=lambda i:-ax[i])  # high freq first
    resolved=set(); pending=ids
    CHUNK=110
    for k in range(0,len(ids),CHUNK):
        if time.time()-START>AX_DEADLINE:
            break
        chunk=ids[k:k+CHUNK]
        url="http://export.arxiv.org/api/query?id_list="+",".join(chunk)+"&max_results="+str(len(chunk)+5)
        txt,_=fetch(url)
        for m in re.finditer(r"<id>http://arxiv.org/abs/([^<]+)</id>",txt):
            resolved.add(norm_abs(m.group(1)))
    # also arxiv old-style sometimes returned as /abs/hep-th/... already handled
    not_found=[i for i in ids if i not in resolved and (time.time()-START<=AX_DEADLINE)]
    # ids we didn't get to check because deadline hit:
    checked=set()
    for k in range(0,len(ids),CHUNK):
        if time.time()-START>AX_DEADLINE: break
        checked.update(ids[k:k+CHUNK])
    unscanned=[i for i in ids if i not in checked]
    return resolved,not_found,unscanned,checked

def doi_one(d):
    u="https://api.crossref.org/works/"+urllib.parse.quote(d)
    txt,code=fetch(u,timeout=20,tries=2)
    if code==200 and '"message"' in txt:
        return (d,True)
    if code==404:
        return (d,False)
    return (d,None)  # error/unknown (not counted as fabricated)

def doi_scan():
    ds=list(doi.keys()); ds.sort(key=lambda x:-doi[x])
    resolved=[]; missing=[]; errored=[]; scanned=0
    with ThreadPoolExecutor(max_workers=10) as ex:
        futures={}
        it=iter(ds)
        # submit in waves honoring deadline
        submitted=0
        futs=[]
        for d in ds:
            if time.time()-START> DOI_DEADLINE: 
                remaining=[x for x in ds if x not in set(futs[0].args[0] for _ in [0]) and False]
                break
            futs.append((d,ex.submit(doi_one,d)))
        for d,f in futs:
            try:
                dd,st=f.result()
                scanned+=1
                if st is True: resolved.append(dd)
                elif st is False: missing.append(dd)
                else: errored.append(dd)
            except Exception:
                errored.append(d)
    return resolved,missing,errored,scanned

ax_res,ax_nf,ax_un,ax_checked=arxiv_scan()
ax_total_checked=len(ax_checked)
print(f"ARXIV: checked {ax_total_checked}/{len(ax)} | resolved {len(ax_res)} | not_found {len(ax_nf)} | unscanned {len(ax_un)}")
print("arXiv NOT_FOUND (high-freq first):", [(i,ax[i]) for i in ax_nf[:40]])

d_res,d_missing,d_err,d_scanned=doi_scan()
print(f"\nDOI: scanned {d_scanned}/{len(doi)} | resolved {len(d_res)} | 404 {len(d_missing)} | errored {len(d_err)}")
print("DOI 404 by freq:", [(m,doi[m]) for m in sorted(d_missing,key=lambda x:-doi[x])[:40]])

out={
 "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
 "arxiv": {"distinct":len(ax),"checked":ax_total_checked,"resolved":len(ax_res),
           "not_found":len(ax_nf),"not_found_ids":[[i,ax[i]] for i in ax_nf],
           "unscanned":len(ax_un)},
 "doi": {"distinct":len(doi),"scanned":d_scanned,"resolved":len(d_res),
         "not_found_404":len(d_missing),"not_found_ids":[[m,doi[m]] for m in sorted(d_missing,key=lambda x:-doi[x])],
         "errored":len(d_err),"unscanned":len(doi)-d_scanned},
 "elapsed_s": round(time.time()-START,1),
}
ax_rate = len(ax_res)/ax_total_checked if ax_total_checked else 0
doi_rate= len(d_res)/d_scanned if d_scanned else 0
out["integrity_rate"]={"arxiv_resolved_frac":round(ax_rate,4),"doi_resolved_frac":round(doi_rate,4)}
json.dump(out,open("full_scan.json","w",encoding="utf-8"),ensure_ascii=False,indent=2)
print(f"\nRATE arXiv={ax_rate:.4f}  DOI={doi_rate:.4f}  elapsed={out['elapsed_s']}s  saved full_scan.json")
