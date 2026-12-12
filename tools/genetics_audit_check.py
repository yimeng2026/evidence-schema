#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""genetics_audit_check.py — 基因/DTC 主张判据组 GCA-G-*（零依赖，标准库）。

单一事实源 registry/genetics-claims.json；与 model_claims_check.py 同构的 Tier-1
确定性判据，可移植复算。纪律参照：ClinGen/ACMG-AMP（Richards 2015 Genet Med）、
GA4GH/HGVS 变异锚、NMPA 体外诊断试剂(械字号)注册。

判据：
  GCA-G-VARIANTANCHOR  变异致病性主张须带 ACMG-AMP 分级 + 可核验变异锚(HGVS/rsID+参考基因组)
  GCA-G-PENETRANCE     以风险作标题主张须同时给绝对风险与人群基线（防 DTC 相对风险夸大）

用法：
  python tools/genetics_audit_check.py selftest
  python tools/genetics_audit_check.py check FILE...

退出码：0 无缺陷，1 存在缺陷，2 用法错误。
"""
from __future__ import annotations

import json
import re
import sys


def _iter(obj, key):
    cur = obj
    for k in key.split("."):
        if not isinstance(cur, dict):
            return None
        cur = cur.get(k)
    return cur


def variant_anchor_check(record):
    """GCA-G-VARIANTANCHOR：asserts_pathogenic 的变异必须给 ACMG-AMP 分级与可定位
    锚(HGVS 或 rsID) + 参考基因组版本，否则致病主张不可核验/不可复算。"""
    flags = []
    for v in record.get("variants", []):
        if not v.get("asserts_pathogenic"):
            continue
        gene = v.get("gene", "?")
        cls = str(v.get("acmg_classification") or "").strip()
        has_loc = bool(str(v.get("hgvs") or "").strip()
                       or str(v.get("rsid") or "").strip())
        build = str(v.get("genome_build") or "").strip()
        if not cls:
            flags.append({
                "judgment": "GCA-G-VARIANTANCHOR", "claim": gene,
                "detail": "变异报告为致病但未给 ACMG-AMP 分类/证据码(如 PVS1+PM2)",
                "action": "补 ACMG-AMP 分级与证据码；无分级则降级为'意义未明(VUS)'",
            })
        if not has_loc or not build:
            flags.append({
                "judgment": "GCA-G-VARIANTANCHOR", "claim": gene,
                "detail": "变异缺可核验锚(需 HGVS 或 rsID，且标注参考基因组版本 GRCh38/37)"
                          "——定位/复算/文献对齐无路",
                "action": "补规范 HGVS(nm_/nc_)或 rsID + genome_build",
            })
    return flags


_REL_RE = re.compile(r"倍|fold|相对风险|风险是|risk (of|is).*(higher|times)", re.I)


def penetrance_headline(record):
    """GCA-G-PENETRANCE：以'风险'为标题主张者，须同时声明绝对风险与人群基线；
    只给相对风险/倍数、或给绝对却不给基线外推 → 缺陷（DTC 式风险夸大）。"""
    flags = []
    for c in record.get("claims", []):
        if not c.get("headline"):
            continue
        rf = c.get("risk_framing")
        if not rf:
            continue
        absolute = rf.get("absolute_risk")
        base_rate = rf.get("base_rate")
        # 合格 = 绝对风险与人群基线齐备；缺一即按夸大处理
        if absolute is None or base_rate is None:
            rel = rf.get("relative_risk")
            only_rel = (rel is not None and absolute is None)
            kind = "仅给相对风险/倍数无绝对风险与基线" if only_rel \
                else "风险标题缺人群基线/绝对风险"
            flags.append({
                "judgment": "GCA-G-PENETRANCE",
                "claim": c.get("text", "")[:80],
                "detail": "标题主张风险(%s)：relative=%s absolute=%s base_rate=%s — %s"
                          % ("外推未声明" if not rf.get("population_declared") else "",
                             rel, absolute, base_rate, kind),
                "action": "并列给出绝对风险+人群基线+外推人群；否则不得作诊断/筛查标题",
            })
    return flags


JUDGMENTS = (variant_anchor_check, penetrance_headline)


def audit(record):
    out = []
    for fn in JUDGMENTS:
        out.extend(fn(record))
    return out


# ------------------------------------------------------------ 锚点（合成示例）
# 说明：以下为 DTC 过度宣称的‘结构模式’复算夹具，非对任何真实公司的指控；
# 真实案例待带一手证据(NMPA 通告/论文)后并入 registry/genetics-claims.json。
GCA_ANCHOR_OVERCLAIM = {
    "id": "ANCHOR-GCA-DTC-OVERCLAIM",
    "product": "示例：消费级肿瘤易感基因检测（结构模式，非真实公司）",
    "regulatory": {"ivd_device_reg": None, "claims_diagnostic_or_screening": True},
    "variants": [
        {"gene": "BRCA1", "asserts_pathogenic": True,
         "acmg_classification": None, "hgvs": None, "rsid": None,
         "genome_build": None},
    ],
    "claims": [
        {"text": "检出BRCA1突变，患乳腺癌风险高", "headline": True,
         "risk_framing": {"relative_risk": 10, "absolute_risk": None,
                          "base_rate": None, "population_declared": False}},
    ],
}

GCA_ANCHOR_CLEAN = {
    "id": "ANCHOR-GCA-COMPLIANT",
    "product": "示例：合规临床级遗传检测报告（正面控制）",
    "regulatory": {"ivd_device_reg": "国药械注准XXXX",
                   "claims_diagnostic_or_screening": True},
    "variants": [
        {"gene": "BRCA1", "asserts_pathogenic": True,
         "acmg_classification": "Pathogenic (PVS1+PM5_supporting)",
         "hgvs": "NM_007294.4:c.68_69del", "rsid": "rs80357382",
         "genome_build": "GRCh38"},
    ],
    "claims": [
        {"text": "BRCA1 致病变异，终身乳腺癌绝对风险约 X%，普通人群基线约 Y%（外推至欧洲裔）",
         "headline": True,
         "risk_framing": {"relative_risk": None, "absolute_risk": 0.6,
                          "base_rate": 0.13, "population_declared": True}},
    ],
}


def selftest():
    ok = True
    got = sorted({x["judgment"] for x in audit(GCA_ANCHOR_OVERCLAIM)})
    if got != ["GCA-G-PENETRANCE", "GCA-G-VARIANTANCHOR"]:
        ok = False
        print("FAIL overclaim: expect PENETRANCE+VARIANTANCHOR, got", got)
    else:
        print("PASS overclaim: 无ACMG分级/无变异锚 + 风险夸大 双触发")
    if audit(GCA_ANCHOR_CLEAN):
        ok = False
        print("FAIL clean: expect none, got",
              [x["judgment"] for x in audit(GCA_ANCHOR_CLEAN)])
    else:
        print("PASS clean: ACMG分级+HGVS/参考基因组+绝对风险+基线 齐备零误报")
    # 边界：非致病断言(VUS)不触发 VARIANTANCHOR
    r = {"id": "t", "product": "x", "variants": [
        {"gene": "X", "asserts_pathogenic": False,
         "acmg_classification": None}], "claims": []}
    if "GCA-G-VARIANTANCHOR" in [x["judgment"] for x in audit(r)]:
        ok = False
        print("FAIL VUS 误报")
    else:
        print("PASS 非致病断言不误报")
    # 边界：绝对+基线齐 但仅缺相对风险字段 → 不应触发 PENETRANCE
    r2 = {"id": "t2", "product": "x", "variants": [], "claims": [
        {"text": "绝对风险", "headline": True,
         "risk_framing": {"absolute_risk": 0.6, "base_rate": 0.13}}]}
    if "GCA-G-PENETRANCE" in [x["judgment"] for x in audit(r2)]:
        ok = False
        print("FAIL 齐备风险误报")
    else:
        print("PASS 绝对风险+基线齐备不误报")
    return 0 if ok else 1


def main(argv):
    if len(argv) >= 2 and argv[1] == "selftest":
        return selftest()
    if len(argv) >= 3 and argv[1] == "check":
        bad = 0
        for path in argv[2:]:
            rec = json.load(open(path, encoding="utf-8"))
            flags = audit(rec)
            print(f"[{rec.get('id', path)}] flags={len(flags)}")
            for x in flags:
                bad += 1
                print("  -", x["judgment"], "|", x["detail"], "|", x["action"])
        return 1 if bad else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
