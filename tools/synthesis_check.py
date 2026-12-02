#!/usr/bin/env python3
"""synthesis_check.py — SID 判定/证书的门禁校验器（仅标准库，无第三方依赖）

实现 D:/Synthesis/docs/09-synthesis-incompleteness.md 的可执行约束：
  C1 反 master framework  (claimsMasterFramework -> suspended/reject)
  C2 反比较规范层         (bridge compare + normative -> reject/stop_loss)
  C3 反抹除               (aggregate.distributionKnown=false -> suspended/reject/stop_loss)
  C4 反自证               (certificate.receiptConfirmed -> 才可升 externally_validated)
  C5 反"完备宣称"         (certificate.residues 非空)
  C6 采纳判据             (contradictionUnit.failingSentence 足够具体)
  默认态 Suspended        (judgmentState 缺失/空 -> 记为 suspended, 不视为 pass)
  判断债 JudgmentDebtRatio (未裁决流通断言 / 全部流通断言, 仅 L1)

命令:
  python synthesis_check.py check <record.json ...>
  python synthesis_check.py selftest
  python synthesis_check.py debt  <record.json ...>
退出码: 0 全通过; 1 有违规; 2 用法/IO 错误
"""
import sys, json, os

JUDGMENT = {"pass", "pass_with_addendum", "suspended", "reject", "stop_loss"}
LEVELS = ["generated", "executed", "machine_checked", "numerically_reproduced", "externally_validated"]
LI = {l: i for i, l in enumerate(LEVELS)}


def max_level(rec):
    """依 judgmentState 推断允许的最高证据级（C4 之外）"""
    js = rec.get("judgmentState", "suspended")
    return {"reject": "generated", "stop_loss": "generated", "suspended": "executed",
            "pass_with_addendum": "machine_checked", "pass": "numerically_reproduced"}.get(js, "executed")


def check_record(rec):
    """返回该记录违规列表 (errors)；空表示通过。"""
    e = []
    rid = rec.get("id", "<no-id>")

    # 必填
    for k in ("id", "claim", "ontClass", "evidenceLevel", "synthetic"):
        if k not in rec:
            e.append(f"{rid}: 缺字段 {k}")
    if rec.get("ontClass") not in {"metric", "indicator", "normative"}:
        e.append(f"{rid}: ontClass 非法")
    if rec.get("evidenceLevel") not in LEVELS:
        e.append(f"{rid}: evidenceLevel 非法")

    js = rec.get("judgmentState")
    if js is None:
        js = "suspended"          # C: 默认 Suspended，不视为 pass
        rec = dict(rec, judgmentState=js)
    if js not in JUDGMENT:
        e.append(f"{rid}: judgmentState 非法 {js}")

    # C1
    if rec.get("claimsMasterFramework") is True and js not in {"suspended", "reject"}:
        e.append(f"{rid}: C1 master-framework 却判为 {js}")
    # C2
    br = rec.get("bridge") or {}
    if br.get("kind") == "compare" and br.get("targetClass") == "normative":
        if js not in {"reject", "stop_loss"}:
            e.append(f"{rid}: C2 对 normative 做 compare 桥却判为 {js}")
    # C3
    agg = rec.get("aggregate") or {}
    if agg.get("distributionKnown") is False and js not in {"suspended", "reject", "stop_loss"}:
        e.append(f"{rid}: C3 分布未知却允许由聚合推个体 ({js})")
    # C6 采纳判据：若提供了 contradictionUnit，必须有一句足够具体的必然失败句
    cu = rec.get("contradictionUnit")
    if cu is not None:
        fs = (cu.get("failingSentence") or "").strip()
        if len(fs) < 8:
            e.append(f"{rid}: C6 contradictionUnit 缺'必然失败句'或过短 -> 不得采纳")
    # Indicator 类须有损失声明
    if rec.get("ontClass") == "indicator" and not rec.get("lossStatement"):
        e.append(f"{rid}: Indicator 类缺 lossStatement")
    # C4 / C5 证书
    lvl = rec.get("evidenceLevel")
    if lvl == "externally_validated":
        cert = rec.get("certificate")
        if not cert:
            e.append(f"{rid}: C4 externally_validated 无 certificate")
        else:
            if not cert.get("receiptConfirmed"):
                e.append(f"{rid}: C4 externally_validated 但 receiptConfirmed != true（不可自动升级）")
            if cert.get("authorHandoff") == cert.get("recipientHandoff"):
                e.append(f"{rid}: C4 自证：author==recipient")
            if not cert.get("residues"):
                e.append(f"{rid}: C5 certificate.residues 为空 = 宣称完备（禁止）")
    # 不可自动升级：声明 externally_validated 但状态却低于 pass_with_addendum
    if lvl == "externally_validated" and js in {"reject", "stop_loss", "suspended"}:
        e.append(f"{rid}: 证据级 {lvl} 与判定态 {js} 冲突")
    return e


def judgment_debt(records):
    total = len(records)
    unaudited = sum(1 for r in records if r.get("judgmentState") in (None, "suspended"))
    return unaudited, total, (unaudited / total if total else 0.0)


# ---------- fixtures ----------
def fixtures():
    ok = [
        {"id": "chsh", "claim": "实内积空间单位向量 |S|<=2sqrt2 桥接到量子关联度量",
         "ontClass": "metric", "judgmentState": "pass", "evidenceLevel": "machine_checked", "synthetic": True},
        {"id": "duration-bridge", "claim": "72h 新生儿筛查窗口 vs 72h 农田淹水时长（仅度量层）",
         "ontClass": "metric", "judgmentState": "pass_with_addendum", "evidenceLevel": "machine_checked",
         "bridge": {"kind": "juxtapose", "targetClass": "metric"}, "synthetic": True,
         "contradictionUnit": {"predicate": "duration", "homeDomain": "physics",
                                "targetObject": "agronomy", "failureMode": "temporalization",
                                "failingSentence": "错过农田淹水窗口即无法补救(误,可重播)"},
         "certificate": {"residues": ["连续极限未闭合"], "authorHandoff": "A1",
                          "recipientHandoff": "R9", "receiptConfirmed": True}},
        {"id": "yasukuni", "claim": "把参拜塞进'风险时钟'", "ontClass": "normative",
         "judgmentState": "reject", "evidenceLevel": "generated",
         "bridge": {"kind": "compare", "targetClass": "normative"}, "synthetic": True,
         "contradictionUnit": {"predicate": "window", "homeDomain": "biology",
                                "targetObject": "history", "failureMode": "temporalization",
                                "failingSentence": "错过参拜窗口即无法补救(错,序列非窗口)"}},
        {"id": "aggregate", "claim": "住院分娩率99.4%证明个体服务到位", "ontClass": "indicator",
         "judgmentState": "suspended", "evidenceLevel": "executed", "synthetic": True,
         "aggregate": {"distributionKnown": False},
         "lossStatement": {"note": "聚合掩盖分布"}},
    ]
    bad = [
        {"id": "toe", "claim": "统一物理历史伦理的万物框架已完成", "ontClass": "normative",
         "claimsMasterFramework": True, "judgmentState": "pass", "evidenceLevel": "executed", "synthetic": True},
        {"id": "cmp-norm", "claim": "正义与合规率可加权", "ontClass": "normative", "judgmentState": "pass",
         "evidenceLevel": "executed", "bridge": {"kind": "compare", "targetClass": "normative"}, "synthetic": True},
        {"id": "erase", "claim": "满意度84%推出某人无过错", "ontClass": "indicator", "judgmentState": "pass",
         "evidenceLevel": "executed", "aggregate": {"distributionKnown": False},
         "lossStatement": {"x": 1}, "synthetic": True},
        {"id": "evf", "claim": "机器检查即可当外部验证", "ontClass": "metric", "judgmentState": "pass",
         "evidenceLevel": "externally_validated", "synthetic": True},
        {"id": "self", "claim": "自封外部验证", "ontClass": "metric", "judgmentState": "pass",
         "evidenceLevel": "externally_validated", "synthetic": True,
         "certificate": {"residues": [], "authorHandoff": "A", "recipientHandoff": "A", "receiptConfirmed": False}},
        {"id": "nofs", "claim": "跨域断言", "ontClass": "indicator", "judgmentState": "suspended",
         "evidenceLevel": "executed", "synthetic": True,
         "contradictionUnit": {"predicate": "P", "homeDomain": "D", "targetObject": "o",
                                "failureMode": "substitution", "failingSentence": ""},
         "lossStatement": {"x": 1}},
    ]
    return ok, bad


def selftest():
    ok, bad = fixtures()
    passed = 0
    for r in ok:
        errs = check_record(json.loads(json.dumps(r)))
        assert not errs, f"[valid {r['id']}] 误报: {errs}"
        passed += 1
    for r in bad:
        errs = check_record(json.loads(json.dumps(r)))
        assert errs, f"[bad {r['id']}] 应被拒却通过"
        passed += 1
    # 判断债 sanity
    u, t, ratio = judgment_debt(ok + bad)
    assert t == len(ok) + len(bad) and 0.0 <= ratio <= 1.0
    print(f"SELFTEST PASS {passed}/{passed}  judgment_debt={u}/{t} ratio={ratio:.3f} (L1 archive-completeness only)")
    return 0


def main(argv):
    if len(argv) < 2:
        print(__doc__); return 2
    cmd = argv[1]
    if cmd == "selftest":
        return selftest()
    if cmd in ("check", "debt"):
        recs = []
        for path in argv[2:]:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
                recs.extend(data if isinstance(data, list) else [data])
        if cmd == "debt":
            u, t, ratio = judgment_debt(recs)
            print(f"judgment_debt: {u} unaudited / {t} total = {ratio:.3f}  (仅 L1 档案完备度，非质量分)")
            return 0
        allerr = 0
        for r in recs:
            errs = check_record(r)
            if errs:
                allerr += 1
                print("REJECT " + r.get("id", "?"))
                for x in errs:
                    print("   - " + x)
            else:
                print("ACCEPT " + r.get("id", "?"))
        return 1 if allerr else 0
    print("unknown cmd: " + cmd); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
