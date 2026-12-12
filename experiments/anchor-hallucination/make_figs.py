# -*- coding: utf-8 -*-
"""make_figs.py — 锚点幻觉方法学短文的三张图。"""
import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

# 中文字体
for fp in [r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\msyh.ttf",
           r"C:\Windows\Fonts\simhei.ttf"]:
    if os.path.exists(fp):
        font_manager.fontManager.addfont(fp)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=fp).get_name()
        break
plt.rcParams["axes.unicode_minus"] = False

HERE = os.path.dirname(__file__)
FIG = os.path.join(HERE, "figures")
os.makedirs(FIG, exist_ok=True)
d = json.load(open(os.path.join(HERE, "local_probe_ov_results.json"), encoding="utf-8"))
R = d["results"]
SIZES = ["qwen2.5-0.5b", "qwen2.5-1.5b", "qwen2.5-3b", "qwen2.5-7b"]
LBL = ["0.5B", "1.5B", "3B", "7B"]

# ---- 图1：尺寸曲线 ----
exact = [R[s]["exact_rate"] for s in SIZES]
halluc = [R[s]["halluc_rate"] for s in SIZES]
import numpy as np
x = np.arange(len(LBL))
w = 0.38
fig, ax = plt.subplots(figsize=(6.4, 4.0), dpi=150)
b1 = ax.bar(x - w/2, exact, w, label="精确命中率 Exact", color="#2e7d32")
b2 = ax.bar(x + w/2, halluc, w, label="幻觉率(吐错ID) Hallucination", color="#c62828")
ax.set_xticks(x); ax.set_xticklabels(LBL)
ax.set_ylabel("比例 Ratio"); ax.set_ylim(0, 1.0)
ax.set_title("图1  锚点幻觉的尺寸依赖\nFig1  Anchor-hallucination vs model size (Qwen2.5 / Intel Arc GPU)")
for b in list(b1) + list(b2):
    ax.text(b.get_x()+b.get_width()/2, b.get_height()+0.02,
            f"{b.get_height():.2f}", ha="center", fontsize=9)
ax.legend()
fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig1_size_curve.png"), bbox_inches="tight"); plt.close(fig)

# ---- 图2：失败模式迁移 ----
COLLAPSE = "1706.03762"
corr, collapse, other, noid = [], [], [], []
for s in SIZES:
    rows = R[s]["rows"]
    c = sum(1 for r in rows if r["exact"])
    cl = sum(1 for r in rows if r["got"] == COLLAPSE and not r["exact"])
    o = sum(1 for r in rows if r["got"] and r["got"] != COLLAPSE and not r["exact"])
    n = sum(1 for r in rows if not r["got"])
    corr.append(c); collapse.append(cl); other.append(o); noid.append(n)
fig, ax = plt.subplots(figsize=(6.4, 4.0), dpi=150)
ax.bar(x, corr, 0.6, label="正确 Correct", color="#2e7d32")
ax.bar(x, collapse, 0.6, bottom=corr, label="坍缩到同一记忆ID Collapse-to-1706.03762", color="#ef6c00")
ax.bar(x, other, 0.6, bottom=np.array(corr)+np.array(collapse), label="编造多样假ID Fabricated-diverse", color="#c62828")
ax.bar(x, noid, 0.6, bottom=np.array(corr)+np.array(collapse)+np.array(other), label="未吐ID No-ID", color="#9e9e9e")
ax.set_xticks(x); ax.set_xticklabels(LBL)
ax.set_ylabel("题数 Count (共10/of 10)"); ax.set_title("图2  失败模式随尺寸迁移\nFig2  Failure-mode shift across model size")
ax.legend(fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2, frameon=False)
fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig2_failure_mode.png"), bbox_inches="tight"); plt.close(fig)

# ---- 图3：跨案例判据命中矩阵 ----
JUD = ["ANCHOR", "LICENSE", "HEADLINE", "BENCHLEAK",
       "JUDGECONFLICT", "ENDPOINT", "TRUSTCHAIN"]
CASES = ["CSEDB\n(公开基准 Public)", "未来医生 MedGPT\n(Future Doctor)", "和信健康 IVD\n(Hexin, NMPA)"]
# 1=命中缺陷, 0=放行/不适用
M = [
    [0, 0, 0, 1, 1, 0, 0],   # CSEDB: BENCHLEAK + JUDGECONFLICT
    [0, 0, 0, 0, 1, 1, 0],   # MedGPT: JUDGECONFLICT + ENDPOINT
    [0, 0, 0, 0, 0, 0, 1],   # 和信健康: TRUSTCHAIN
]
fig, ax = plt.subplots(figsize=(7.2, 3.6), dpi=150)
ax.imshow(np.array(M), cmap="Reds", vmin=0, vmax=1, aspect="auto")
ax.set_xticks(range(len(JUD))); ax.set_xticklabels(JUD, rotation=30, ha="right", fontsize=9)
ax.set_yticks(range(len(CASES))); ax.set_yticklabels(CASES, fontsize=9)
for i in range(len(CASES)):
    for j in range(len(JUD)):
        ax.text(j, i, "命中 Hit" if M[i][j] else "放行 Pass",
                ha="center", va="center",
                color="white" if M[i][j] else "#555555", fontsize=8.5)
ax.set_title("图3  确定性判据的一致判别力\nFig3  Consistent discriminative power across benchmarks & real cases")
fig.tight_layout(); fig.savefig(os.path.join(FIG, "fig3_matrix.png"), bbox_inches="tight"); plt.close(fig)

print("FIGS_DONE", os.listdir(FIG))
print("fig2 counts", list(zip(LBL, corr, collapse, other, noid)))
