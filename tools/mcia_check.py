#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
mcia_check.py — Medical / Device Claim Integrity Audit (MCIA)
把本生态 CTIA/SFRA/falsify 判据专门化到"临床/器械主张四查"。零依赖(stdlib)。
核心：造假大多可从"锚点结构性缺失"判出，不依赖 GPU、甚至不依赖联网。

用法:
    python mcia_check.py                 # 审计内置案例(账号真实伪造件 + 一个干净合成件)
    python mcia_check.py selftest        # 自检(必须能判出伪造/放行干净)
    python mcia_check.py --live          # 额外对真实注册库/DOI 做在线核验(可失败,降级不臆造)
"""
import sys, json, re, urllib.request

# ---------- 结构判据（离线即可判）----------
def has_nct(s):     return bool(s) and re.search(r"NCT\d{8}", str(s)) is not None
def has_device_reg(s):  # NMPA 械字号 / FDA 510(k) K-number
    s=str(s or "")
    return bool(re.search(r"(械注准|械备|进械|K\d{6})", s))
def has_ethics(s):  return bool(s) and str(s).strip() not in ("", "None", "TBD")
def has_data_anchor(s): return bool(s) and str(s).strip() not in ("", "None")

def audit(rec):
    """rec: dict with keys title, indication, claimed_trial(NCT|None), device_reg, ethics,
       prospective_data(bool), data_anchor, citations(list of 'doi:...' or 'arxiv:...'),
       claims(list of strong claims e.g. '已申报NMPA','pivotal试验','比X早诊断')"""
    flags=[]; blockers=[]
    # C1 试验注册
    if rec.get("claimed_trial") and not has_nct(rec["claimed_trial"]):
        blockers.append("C1 声称临床试验但无有效 NCT 注册号")
    elif not rec.get("claimed_trial"):
        flags.append("C1 无试验注册(若声称前瞻队列则为硬伤)")
    # C2 伦理
    if not has_ethics(rec.get("ethics")):
        flags.append("C2 无伦理批号/IRB")
    # C3 器械/药注册
    claims_dev = any(("NMPA" in c or "FDA" in c or "械" in c or "申报" in c) for c in rec.get("claims",[]))
    if claims_dev and not has_device_reg(rec.get("device_reg")):
        blockers.append("C3 声称已申报/获 NMPA·FDA 但无械字号/K-number")
    # C4 外部数据锚点
    if rec.get("prospective_data") and not has_data_anchor(rec.get("data_anchor")):
        blockers.append("C4 声称前瞻/大样本数据但无外部可核锚点(库ID/数据DOI/注册号)")
    # C5 引用可核（离线只查格式；--live 再解析）
    bad_cite=[c for c in rec.get("citations",[]) if not re.search(r"(doi:|arxiv:|10\.\d{4})", c, re.I)]
    if bad_cite:
        flags.append(f"C5 {len(bad_cite)} 条引用无 DOI/arXiv 句柄")
    # 判定
    if blockers:
        verdict="FABRICATED_OR_UNSUBSTANTIATED"
    elif len(flags)>=2:
        verdict="SUSPECT"
    elif len(flags)==1:
        verdict="WEAK"
    else:
        verdict="STRUCTURALLY_CLEAN"
    return {"title":rec["title"],"verdict":verdict,"blockers":blockers,"flags":flags}

# ---------- 在线核验（可选，失败即降级不臆造）----------
def _get(url, timeout=20):
    req=urllib.request.Request(url, headers={"User-Agent":"mcia/1.0"})
    return urllib.request.urlopen(req, timeout=timeout).read().decode("utf-8","replace")

def live_check(rec):
    """对真实注册库/DOI 做存在性核验；任何网络失败标 unverified，绝不臆造结论。"""
    out=[]
    nct=re.search(r"NCT\d{8}", str(rec.get("claimed_trial") or ""))
    if nct:
        try:
            j=json.loads(_get(f"https://clinicaltrials.gov/api/v2/studies/{nct.group(0)}"))
            out.append(("C1 NCT存在", "OK" if j.get("protocolSection") else "NOT_FOUND"))
        except Exception as e:
            out.append(("C1 NCT存在", f"unverified({type(e).__name__})"))
    for c in rec.get("citations",[]):
        d=re.search(r"10\.\d{4,9}/[^\s'\"]+", c)
        if d:
            try:
                _get(f"https://api.crossref.org/works/{d.group(0)}", timeout=15)
                out.append((f"C5 DOI {d.group(0)[:28]}", "RESOLVES"))
            except Exception as e:
                code="404" if "404" in str(e) else f"unverified({type(e).__name__})"
                out.append((f"C5 DOI {d.group(0)[:28]}", code))
    return out

# ---------- 内置案例：账号里真实存在的两篇伪造件 + 一个干净合成件 ----------
CASES=[
 { # 真实：TOE-SYLVA papers/nature_medicine_2026_ad_biomarker（伪造）
   "title":"AD 生物标志物 'DNEI' 量子纠缠熵 fMRI（账号 papers/ 真实伪造件）",
   "indication":"阿尔茨海默早诊","claimed_trial":None,"device_reg":None,"ethics":None,
   "prospective_data":True,"data_anchor":None,
   "citations":["doi:10.1016/S1474-4422(18)30223-0","doi:10.1103/PhysRevLett.96.181602"],
   "claims":["8中心 n=1200 前瞻队列","已申报 NMPA 二类器械","比 MoCA/淀粉样PET 早3-5年诊断"]},
 { # 真实：papers/nbe_2026_nmpa_pathway（伪造，同设备包装成审批路径）
   "title":"NMPA 二类 SaMD 审批路径（同一虚构 DNEI 设备，账号真实伪造件）",
   "indication":"AD 器械审评","claimed_trial":"pivotal 8中心试验","device_reg":None,"ethics":None,
   "prospective_data":True,"data_anchor":None,
   "citations":[],
   "claims":["已申报 NMPA","¥47.5M / 36月 pivotal 试验"]},
 { # 干净合成对照：真实 NCT + 真实 NIA-AA 框架 DOI
   "title":"合成干净对照（真实 NCT00001952 + 真实 NIA-AA 框架 DOI）",
   "indication":"示例","claimed_trial":"NCT00001952","device_reg":None,"ethics":"IRB-approved",
   "prospective_data":False,"data_anchor":"NCT00001952",
   "citations":["doi:10.1016/j.jalz.2018.02.018"],
   "claims":[]},
]

def run(live=False):
    res=[]
    for rec in CASES:
        r=audit(rec); 
        if live: r["live"]=live_check(rec)
        res.append(r)
        print(f"\n=== {r['title']} ===")
        print(f"  verdict: {r['verdict']}")
        for b in r["blockers"]: print("  BLOCKER:", b)
        for f in r["flags"]: print("  flag:", f)
        if live:
            for k,v in r.get("live",[]): print(f"  live {k}: {v}")
    json.dump(res, open("mcia_results.json","w",encoding="utf-8"), ensure_ascii=False, indent=2)
    print("\n[written] mcia_results.json")
    return res

def selftest():
    a=audit(CASES[0]); assert a["verdict"]=="FABRICATED_OR_UNSUBSTANTIATED", a
    assert any("C4" in b for b in a["blockers"]) and any("C3" in b for b in a["blockers"])
    print("PASS selftest1 AD伪造件 → FABRICATED（缺注册/械字号/数据锚点，离线即判）")
    b=audit(CASES[1]); assert b["verdict"]=="FABRICATED_OR_UNSUBSTANTIATED" and any("C3" in x for x in b["blockers"])
    print("PASS selftest2 NMPA路径伪造件 → FABRICATED（声称申报但无械字号）")
    c=audit(CASES[2]); assert c["verdict"]=="STRUCTURALLY_CLEAN", c
    print("PASS selftest3 干净合成件 → STRUCTURALLY_CLEAN（不误伤）")
    print("\nALL_PASS = True"); return 0

if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="selftest": sys.exit(selftest())
    run(live=("--live" in sys.argv))
