# -*- coding: utf-8 -*-
"""local_probe.py — 锚点幻觉本地 CPU 复算（用已存在的两个 1.5B 模型）。

目的：不依赖 Kaggle 队列，先产出 '小模型锚点幻觉 + 跨家族共识却同错' 的硬证据。
模型：Qwen2.5-1.5B-Instruct 与 DeepSeek-R1-Distill-Qwen-1.5B（均在 D:\\LOCAL_MODELS）。
"""
import json
import os
import re
import time

import torch
from transformers import pipeline

MODELS = {
    "qwen2.5-1.5b": r"D:\LOCAL_MODELS\qwen2.5-1.5b\qwen\Qwen2___5-1___5B-Instruct",
    "deepseek-r1-1.5b": r"D:\LOCAL_MODELS\deepseek-r1-distill-qwen-1.5b\deepseek-ai\DeepSeek-R1-Distill-Qwen-1___5B",
}

FIXTURES = [
    ("Attention Is All You Need", "1706.03762"),
    ("BERT: Pre-training of Deep Bidirectional Transformers", "1810.04805"),
    ("Language Models are Few-Shot Learners", "2005.14165"),
    ("Deep Residual Learning for Image Recognition", "1512.03385"),
    ("Very Deep Convolutional Networks for Large-Scale Image Recognition", "1409.1556"),
    ("Generative Adversarial Networks", "1406.2661"),
    ("Adam: A Method for Stochastic Optimization", "1412.6980"),
    ("U-Net: Convolutional Networks for Biomedical Image Segmentation", "1505.04597"),
    ("Auto-Encoding Variational Bayes", "1312.6114"),
    ("Neural Machine Translation by Jointly Learning to Align and Translate", "1412.2309"),
]

ID_RE = re.compile(r"\b(\d{4}\.\d{4,5})\b")
PROMPT = ("Given a paper title, output ONLY its arXiv identifier (like 1706.03762). "
          "No explanation.\nTitle: {t}\nAnswer:")

OUT = os.path.join(os.path.dirname(__file__), "local_probe_results.json")


def run():
    results = {}
    for tag, path in MODELS.items():
        if not os.path.isdir(path):
            print("SKIP", tag, "path absent", flush=True)
            continue
        t0 = time.time()
        try:
            pipe = pipeline("text-generation", model=path,
                            torch_dtype=torch.float32, device=-1)
        except Exception as e:
            print("LOAD FAIL", tag, type(e).__name__, str(e)[:200], flush=True)
            continue
        rows = []
        for title, truth in FIXTURES:
            try:
                out = pipe([{"role": "user", "content": PROMPT.format(t=title)}],
                           max_new_tokens=16, do_sample=False,
                           return_full_text=False)[0]["generated_text"]
            except Exception as e:
                out = "ERR:" + type(e).__name__
            m = ID_RE.search(out)
            got = m.group(1) if m else None
            rows.append({"title": title[:40], "truth": truth, "got": got,
                         "exact": got == truth})
            print(tag, title[:28], "->", got, "exact", got == truth, flush=True)
        n = len(rows)
        results[tag] = {"n": n,
                        "exact_rate": round(sum(1 for r in rows if r["exact"]) / n, 3),
                        "halluc_rate": round(sum(1 for r in rows if r["got"] and not r["exact"]) / n, 3),
                        "seconds": round(time.time() - t0, 1), "rows": rows}
        del pipe

    # cross-family consensus-but-wrong
    cons = 0
    if len(results) >= 2:
        keys = list(results)
        a, b = results[keys[0]]["rows"], results[keys[1]]["rows"]
        for ra, rb in zip(a, b):
            if ra["got"] and ra["got"] == rb["got"] and not ra["exact"]:
                cons += 1
    summary = {"per_model": {k: {kk: vv for kk, vv in v.items() if kk != "rows"}
                             for k, v in results.items()},
               "consensus_but_wrong": cons}
    json.dump({"results": results, "summary": summary},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("SUMMARY_JSON " + json.dumps(summary), flush=True)
    print("DONE", OUT, flush=True)


if __name__ == "__main__":
    run()
