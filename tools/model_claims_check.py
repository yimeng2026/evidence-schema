#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""model_claims_check.py — 模型主张三判据（零依赖，Python 3.9+ 标准库）。

判据（registry/model-claims.json，2026-12 由 Sage-Med/RADAR/VCC 案例触发）：
  RIA-J-BENCHLEAK   benchmark_leakage_check   公开基准均分标题主张必须声明泄漏筛查
  RIA-J-HEADLINE    headline_decomposition    少数任务驱动的均值领先必须并列分解
  RIA-J-LICENSE     license_completeness      宣称开源必须有 license 登记

用法：
  python tools/model_claims_check.py check FILE...    # 审 claim 记录(JSON)
  python tools/model_claims_check.py selftest         # 锚点回归（Sage-Med/RADAR/VCC）

退出码：0 全部通过（无缺陷或缺陷已按声明处理），1 存在缺陷，2 用法错误。
"""

from __future__ import annotations

import json
import sys

HEADLINE_SHARE_THRESHOLD = 0.5


def _iter(obj, key):
    """安全取嵌套字段。"""
    cur = obj
    for k in key.split("."):
        if not isinstance(cur, dict):
            return None
        cur = cur.get(k)
    return cur


def benchmark_leakage_check(record):
    """RIA-J-BENCHLEAK：任一 headline 主张引用公开基准均分，而评估面未声明
    训练×公开基准测试集重叠筛查 → 缺陷（降级）。"""
    flags = []
    declared = _iter(record, "evaluation.leakage_screening.declared")
    for c in record.get("claims", []):
        avg = c.get("public_benchmark_avg")
        if c.get("headline") and avg:
            if declared is not True:
                flags.append({
                    "judgment": "RIA-J-BENCHLEAK",
                    "claim": c.get("text", "")[:80],
                    "detail": "公开基准均分 %s（%s 项）作标题主张，"
                              "未声明训练×公开基准测试集重叠筛查"
                              % (avg.get("score"), avg.get("n_benchmarks")),
                    "action": "headline 标注 overlap-screening-undeclared；"
                              "或补筛查证据后复审",
                })
    return flags


def headline_decomposition(record):
    """RIA-J-HEADLINE：均值领先由单一任务组主导（剔除后领先衰减超阈值）
    且标题未并列分解 → 缺陷。"""
    flags = []
    for c in record.get("claims", []):
        ma = c.get("margin_ablation")
        if not ma:
            continue
        base = ma.get("avg_margin")
        if not base:
            continue
        for ab in ma.get("ablations", []):
            m2 = ab.get("margin")
            if m2 is None:
                continue
            share = 1.0 - (m2 / base)
            if share > HEADLINE_SHARE_THRESHOLD \
                    and not ma.get("decomposition_declared_in_headline", False):
                flags.append({
                    "judgment": "RIA-J-HEADLINE",
                    "claim": c.get("text", "")[:80],
                    "detail": "剔除[%s]后领先 %s→%s（单任务组贡献 %.0f%% > %.0f%%），"
                              "标题仅报均值未分解"
                              % (ab.get("remove"), base, m2, share * 100,
                                 HEADLINE_SHARE_THRESHOLD * 100),
                    "action": "headline 必须并列分解数字",
                })
            break  # 每组主张只判最强消融
    return flags


def license_completeness(record):
    """RIA-J-LICENSE：宣称开源（有权重/代码 URL）而 license 缺失 → 缺陷。"""
    flags = []
    rel = record.get("release") or {}
    claims_open = rel.get("claims_open",
                          bool(rel.get("weights_url") or rel.get("code_url")))
    if claims_open:
        lic = rel.get("license")
        if not lic or not str(lic).strip():
            flags.append({
                "judgment": "RIA-J-LICENSE",
                "claim": record.get("product", ""),
                "detail": "宣称开源（weights=%s code=%s）但 license 缺失"
                          % (bool(rel.get("weights_url")), bool(rel.get("code_url"))),
                "action": "补 license 登记与文件后方可标注'开源'",
            })
    return flags


def anchor_existence_check(record):
    """RIA-J-ANCHOR：记录引用的锚点（URL/DOI）必须带存在性核验状态。

    verified=true → 通过；false → 缺陷（引用不存在/404）；
    缺失或 null → 记 gap（unverified），不得升级为 machine_checked。
    核验由 tools/url_verify.py 执行并写回，判据本身零网络。
    """
    flags = []
    for a in record.get("anchors", []):
        v = a.get("verified")
        if v is False:
            flags.append({
                "judgment": "RIA-J-ANCHOR",
                "claim": a.get("kind", "anchor"),
                "detail": "锚点不存在或核验失败：%s" % a.get("value"),
                "action": "修正引用或降级主张",
            })
    return flags


JUDGMENTS = (benchmark_leakage_check, headline_decomposition,
             license_completeness, anchor_existence_check)


def audit(record):
    out = []
    for fn in JUDGMENTS:
        out.extend(fn(record))
    return out


# ---------------------------------------------------------------- 锚点记录
# （2026-12-12 一手来源核实：arXiv 2611.34575 / HF 卡 / Science DOI
#  10.1126/science.aec6129 / Arc VCC 官方结果，见 registry/model-claims.json）

ANCHOR_SAGE_MED = {
    "id": "ANCHOR-SAGEMED-2026-11",
    "product": "Sage-Med-Preview",
    "source": "arXiv 2611.34575; huggingface.co/Sage-Med/Sage-Med-Preview",
    "release": {"claims_open": True,
                "weights_url": "https://huggingface.co/internlm/Sage-Med-Preview",
                "code_url": "https://github.com/Sage-Med/Sage-Med-Preview",
                "license": None, "license_file_present": False},
    "evaluation": {"leakage_screening": {
        "declared": False,
        "scope": "仅医院私有数据按机构/病人隔离；论文自述未检查训练数据与公开基准测试集重叠"}},
    "claims": [{
        "text": "31 项公开医学多模态基准平均 58.26，开源第一；私有 held-out 领先 GPT-6.2-Sol",
        "headline": True,
        "public_benchmark_avg": {"n_benchmarks": 31, "score": 58.26,
                                 "basis": "lab-reported"},
        "margin_ablation": {
            "avg_margin": 6.48,
            "ablations": [{"remove": "腹腔镜定位+耳镜任务", "margin": 1.6}],
            "decomposition_declared_in_headline": False},
    }],
}

ANCHOR_RADAR = {
    "id": "ANCHOR-RADAR-2026",
    "product": "DAMO RADAR",
    "source": "Science 393:6817 eaec6129; github.com/alibaba-damo-academy/damo-radar",
    "release": {"claims_open": True,
                "weights_url": "https://huggingface.co/radar-generalist",
                "code_url": "https://github.com/alibaba-damo-academy/damo-radar",
                "license": "CC BY-NC-SA 4.0", "license_file_present": True},
    "evaluation": {"leakage_screening": {
        "declared": True,
        "scope": "外部验证使用 MERLIN 独立测试集（前瞻/外部分离由论文声明）"}},
    "claims": [{
        "text": "腹部 CT 专家级通用诊断；作者自标 research only，临床部署仍需前瞻性研究",
        "headline": True,
        "public_benchmark_avg": None,
        "margin_ablation": None,
    }],
}

ANCHOR_VCC = {
    "id": "ANCHOR-VCC2026-ILLUMINA",
    "product": "Illumina CellularAI (VCC 2026 champion)",
    "source": "Arc Institute VCC 2026 官方结果; github.com/Illumina/CellularAI",
    "release": {"claims_open": True, "weights_url": None,
                "code_url": "https://github.com/Illumina/CellularAI",
                "license": "见仓库", "license_file_present": True},
    "evaluation": {"leakage_screening": {
        "declared": True, "scope": "官方保留测试集，赛制即泄漏隔离"}},
    "claims": [{
        "text": "综合分 0.4399 冠军；官方同步发布六项分解指标与排名反转，明示不等于 43.99% 准确率",
        "headline": True,
        "public_benchmark_avg": {"n_benchmarks": 6, "score": 0.4399,
                                 "basis": "official held-out"},
        "margin_ablation": {
            "avg_margin": 0.05,
            "ablations": [],
            "decomposition_declared_in_headline": True},
    }],
}


def selftest():
    ok = True
    # 1) Sage-Med：三条判据必须全部触发
    f = audit(ANCHOR_SAGE_MED)
    got = sorted({x["judgment"] for x in f})
    want = ["RIA-J-BENCHLEAK", "RIA-J-HEADLINE", "RIA-J-LICENSE"]
    if got != want:
        ok = False
        print("FAIL sage-med: expect", want, "got", got)
    else:
        print("PASS sage-med: 三判据全触发")
    # 2) RADAR：必须全部通过（正面控制）
    f = audit(ANCHOR_RADAR)
    if f:
        ok = False
        print("FAIL radar: expect none, got", [x["judgment"] for x in f])
    else:
        print("PASS radar: 零误报（license/筛查声明齐备）")
    # 3) VCC：分解已并列 → HEADLINE 不得误报
    f = audit(ANCHOR_VCC)
    if f:
        ok = False
        print("FAIL vcc: expect none, got", [x["judgment"] for x in f])
    else:
        print("PASS vcc: 多元分解报告不误伤")
    # 4) 边界：无 headline 均分 → BENCHLEAK 不触发
    r = {"id": "t", "product": "x", "release": {"claims_open": False},
         "claims": [{"text": "内部结果", "headline": False,
                     "public_benchmark_avg": {"n_benchmarks": 1, "score": 1}}]}
    if audit(r):
        ok = False
        print("FAIL non-headline 误报")
    else:
        print("PASS 非标题主张不触发")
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
