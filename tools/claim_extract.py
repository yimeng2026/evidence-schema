#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""claim_extract.py — 双模型共识提取 → model-claim 记录（判据输入层）。

设计（与 score-universal-ir 共识引擎同构）：
  两个**不同家族**的本地模型（Qwen2.5-1.5B-Instruct / DeepSeek-R1-Distill-Qwen-1.5B，
  均在 D:\LOCAL_MODELS）各自从原始文本提取结构化主张记录，字段级合并：
  一致 → 采纳；不一致 → 标 needs_review（不静默取其一）。
  提取只负责"文本里说了什么"；判据裁决在 model_claims_check.py（确定性层）。

用法：
  python tools/claim_extract.py SOURCE.md --out record.json
  python tools/claim_extract.py SOURCE.md --out record.json --single qwen
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

MODELS = {
    "qwen": r"D:\LOCAL_MODELS\qwen2.5-1.5b\qwen\Qwen2___5-1___5B-Instruct",
    "deepseek": r"D:\LOCAL_MODELS\deepseek-r1-distill-qwen-1.5b"
                r"\deepseek-ai\DeepSeek-R1-Distill-Qwen-1___5B",
}

PROMPT = """你是学术诚信审计的记录员。从下面的文本中提取"模型/系统主张记录"，只输出一个 JSON 对象，不要解释。字段：
{"id":"ANCHOR-产品名","product":"产品名","source":"出处",
"release":{"claims_open":true/false,"weights_url":"...或null","code_url":"...或null","license":"许可证名，文本没写就填null"},
"evaluation":{"leakage_screening":{"declared":true/false,"scope":"筛查范围描述或null"}},
"claims":[{"text":"标题主张原文","headline":true,
"public_benchmark_avg":{"n_benchmarks":数字,"score":数字}或null,
"margin_ablation":{"avg_margin":数字,"ablations":[{"remove":"任务组","margin":数字}],"decomposition_declared_in_headline":true/false}或null}]}
规则：declared 只有在文本明确说检查了训练/测试重叠时才为 true；license 没写就是 null。"""


def load_pipe(path):
    from transformers import pipeline
    return pipeline("text-generation", model=path, device=-1)


def gen(pipe, path, text):
    msgs = [{"role": "user", "content": PROMPT + "\n\n文本：\n" + text[:6000]}]
    try:
        from transformers.utils import is_chat_template_ready  # noqa
    except Exception:
        pass
    out = pipe(msgs, max_new_tokens=900, do_sample=False,
               temperature=None, top_p=None)
    raw = out[0]["generated_text"]
    if isinstance(raw, list):  # chat 返回可能含消息列表
        raw = raw[-1]["content"]
    if isinstance(raw, dict):
        raw = raw.get("content", "")
    # 剥离思维链
    m = re.search(r"<answer>(.*?)</answer>", raw, re.S)
    if m:
        raw = m.group(1)
    i, j = raw.find("{"), raw.rfind("}")
    if i < 0 or j < 0:
        return None
    try:
        return json.loads(raw[i:j + 1])
    except Exception:
        return None


def merge(a, b):
    """字段级共识：一致采纳；不一致 → 取 a 并标 needs_review。"""
    review = []

    def walk(pa, pb, path=""):
        if isinstance(pa, dict) and isinstance(pb, dict):
            for k in set(pa) | set(pb):
                walk(pa.get(k), pb.get(k), path + "." + k)
        elif pa != pb and (pa is not None or pb is not None):
            review.append(path)

    out = json.loads(json.dumps(a)) if a else b
    if a and b:
        walk(a, b)
    return out, review


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source")
    ap.add_argument("--out", default="record.json")
    ap.add_argument("--single", choices=list(MODELS), default=None)
    A = ap.parse_args()
    text = open(A.source, encoding="utf-8").read()

    keys = [A.single] if A.single else list(MODELS)
    views = {}
    for k in keys:
        print(f"[extract] {k} 推理中（CPU）…", flush=True)
        pipe = load_pipe(MODELS[k])
        views[k] = gen(pipe, MODELS[k], text)
        del pipe
    vals = [v for v in views.values() if v]
    if not vals:
        print("两模型均未产出合法 JSON", file=sys.stderr)
        return 1
    rec, review = merge(*vals) if len(vals) == 2 else (vals[0], [])
    rec["_meta"] = {"views": list(views), "needs_review": review,
                    "extraction": "dual-model consensus (local, deterministic temp=0)"}
    json.dump(rec, open(A.out, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("written", A.out, "| needs_review:", review)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
