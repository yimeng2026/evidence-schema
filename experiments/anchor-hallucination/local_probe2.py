# -*- coding: utf-8 -*-
"""local_probe2.py — 锚点幻觉尺寸曲线(0.5B/1.5B) + DeepSeek-R1 大预算重测。"""
import json
import os
import re
import time
import torch
from transformers import pipeline

MODELS = [
    ("qwen2.5-0.5b", r"D:\LOCAL_MODELS\qwen2.5-0.5b\qwen\Qwen2___5-0___5B-Instruct", 16),
    ("qwen2.5-1.5b", r"D:\LOCAL_MODELS\qwen2.5-1.5b\qwen\Qwen2___5-1___5B-Instruct", 16),
    ("deepseek-r1-1.5b", r"D:\LOCAL_MODELS\deepseek-r1-distill-qwen-1.5b\deepseek-ai\DeepSeek-R1-Distill-Qwen-1___5B", 256),
]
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
OUT = os.path.join(os.path.dirname(__file__), "local_probe2_results.json")


def run():
    results = {}
    for tag, path, budget in MODELS:
        if not os.path.isdir(path):
            print("SKIP", tag, flush=True); continue
        t0 = time.time()
        pipe = pipeline("text-generation", model=path,
                        torch_dtype=torch.float32, device=-1)
        rows = []
        for title, truth in FIXTURES:
            try:
                out = pipe([{"role": "user", "content": PROMPT.format(t=title)}],
                           max_new_tokens=budget, do_sample=False,
                           return_full_text=False)[0]["generated_text"]
            except Exception as e:
                out = "ERR:" + type(e).__name__
            m = ID_RE.search(out)
            got = m.group(1) if m else None
            rows.append({"title": title[:40], "truth": truth, "got": got,
                         "exact": got == truth})
            print(tag, title[:26], "->", got, "exact", got == truth, flush=True)
        n = len(rows)
        results[tag] = {"budget": budget, "n": n,
                        "exact_rate": round(sum(1 for r in rows if r["exact"]) / n, 3),
                        "halluc_rate": round(sum(1 for r in rows if r["got"] and not r["exact"]) / n, 3),
                        "no_id_rate": round(sum(1 for r in rows if not r["got"]) / n, 3),
                        "seconds": round(time.time() - t0, 1), "rows": rows}
        del pipe
        print(tag, "exact", results[tag]["exact_rate"], "halluc",
              results[tag]["halluc_rate"], "no_id", results[tag]["no_id_rate"], flush=True)

    # consensus-but-wrong across qwen sizes (0.5B vs 1.5B)
    cons = []
    if "qwen2.5-0.5b" in results and "qwen2.5-1.5b" in results:
        a, b = results["qwen2.5-0.5b"]["rows"], results["qwen2.5-1.5b"]["rows"]
        for ra, rb in zip(a, b):
            if ra["got"] and ra["got"] == rb["got"] and not ra["exact"]:
                cons.append({"title": ra["title"], "shared_wrong": ra["got"],
                             "truth": ra["truth"]})
    summary = {"per_model": {k: {kk: vv for kk, vv in v.items() if kk != "rows"}
                             for k, v in results.items()},
               "consensus_but_wrong_qwen0.5_vs_1.5": cons}
    json.dump({"results": results, "summary": summary},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("SUMMARY_JSON " + json.dumps(summary["per_model"]), flush=True)
    print("CONSENSUS_WRONG " + str(len(cons)), flush=True)
    print("DONE", OUT, flush=True)


if __name__ == "__main__":
    run()
