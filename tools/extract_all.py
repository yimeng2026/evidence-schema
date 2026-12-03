import glob, os, re, collections, json
root=r"C:\mwtmp\gh\slim"
arx=re.compile(r'arXiv[:\s]*(\d{4}\.\d{4,5}|[a-z-]+(?:\.[A-Z]{2})?/\d{7})', re.I)
# DOI: 10.xxxx/ rest until whitespace/quote/paren/comma, but keep balanced-ish
doi=re.compile(r'10\.\d{4,9}/[^\s"\'\)\]<>,;]+')
files=(glob.glob(root+r"\framework\*.md")+glob.glob(root+r"\papers\**\*.md",recursive=True)
       +glob.glob(root+r"\papers\**\*.tex",recursive=True)+glob.glob(root+r"\**\*.md",recursive=True)[:4000])
axc=collections.Counter(); doc=collections.Counter()
def norm_doi(d):
    d=d.strip().rstrip('.,;)]\'"')
    return d
for f in files:
    try: s=open(f,encoding="utf-8",errors="replace").read()
    except: continue
    for m in arx.finditer(s):
        axc[m.group(1).strip().lower()]+=1
    for m in doi.finditer(s):
        doc[norm_doi(m.group(0))]+=1
data={"arxiv":dict(axc),"doi":dict(doc)}
json.dump(data, open("all_refs.json","w",encoding="utf-8"), ensure_ascii=False)
print("distinct arXiv=",len(axc),"distinct DOI=",len(doc))
print("arXiv total mentions=",sum(axc.values()),"DOI total mentions=",sum(doc.values()))
