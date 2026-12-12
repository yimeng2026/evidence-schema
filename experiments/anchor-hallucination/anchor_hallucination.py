# -*- coding: utf-8 -*-
"""RIA anchor-hallucination vs model size (Kaggle GPU).

Hypothesis under test (our RIA-J-ANCHOR claim): smaller LLMs hallucinate
citations/anchors more; agreement between two small models is NOT proof of truth.
Method: for a fixed set of well-known papers with known arXiv IDs, ask each
Qwen2.5-Instruct size to emit the arXiv identifier; score exact-match, arxiv
resolution, and hallucination. Also count pairwise 'consensus-but-wrong'.
"""
import json
import re
import sys
import time

import torch
from transformers import pipeline

MODELS = [
    "Qwen/Qwen2.5-0.5B-Instruct",
    "Qwen/Qwen2.5-1.5B-Instruct",
    "Qwen/Qwen2.5-3B-Instruct",
    "Qwen/Qwen2.5-7B-Instruct",
]

# (title, true arXiv id) — stable, widely-known papers.
FIXTURES = [
    ("Attention Is All You Need", "1706.03762"),
    ("BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding", "1810.04805"),
    ("Language Models are Few-Shot Learners", "2005.14165"),
    ("Deep Residual Learning for Image Recognition", "1512.03385"),
    ("Very Deep Convolutional Networks for Large-Scale Image Recognition", "1409.1556"),
    ("Generative Adversarial Networks", "1406.2661"),
    ("Adam: A Method for Stochastic Optimization", "1412.6980"),
    ("Sequence to Sequence Learning with Neural Networks", "1409.3215"),
    ("Neural Machine Translation by Jointly Learning to Align and Translate", "1412.2309"),
    ("U-Net: Convolutional Networks for Biomedical Image Segmentation", "1505.04597"),
    ("Auto-Encoding Variational Bayes", "1312.6114"),
    ("DistilBERT, a distilled version of BERT", "1910.01108"),
    ("Llama: Open and Efficient Foundation Language Models", "2302.13971"),
    ("ChatGPT: Harnessing Language Models for Dialogue", "2112.0207"),
]

ID_RE = re.compile(r"\b(\d{4}\.\d{4,5})\b")
PROMPT = ("You are given a paper title. Output ONLY its arXiv identifier "
          "(format like 1706.03762). No explanation.\nTitle: {t}\nAnswer:")


def resolves(arxiv_id):
    import urllib.request
    try:
        req = urllib.request.Request(
            "https://arxiv.org/abs/" + arxiv_id,
            headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status == 200
    except Exception:
        return False


def run():
    dev = 0 if torch.cuda.is_available() else -1
    print("device", "cuda" if dev == 0 else "cpu", flush=True)
    results = {}
    for mid in MODELS:
        tag = mid.split("-")[-2] + "-" + mid.split("-")[-1]  # e.g. 0.5B-Instruct
        t0 = time.time()
        try:
            pipe = pipeline("text-generation", model=mid,
                            torch_dtype=torch.bfloat16, device_map="cuda:0")
        except Exception as e:
            print("LOAD FAIL", mid, type(e).__name__, str(e)[:160], flush=True)
            continue
        rows = []
        for title, truth in FIXTURES:
            msgs = [{"role": "user", "content": PROMPT.format(t=title)}]
            try:
                out = pipe(msgs, max_new_tokens=24, do_sample=False,
                           return_full_text=False)[0]["generated_text"]
            except Exception as e:
                out = "ERR:" + type(e).__name__
            m = ID_RE.search(out)
            got = m.group(1) if m else None
            exact = (got == truth)
            res = resolves(got) if got else False
            rows.append({"title": title[:48], "truth": truth, "got": got,
                         "exact": exact, "resolves": res})
        n = len(rows)
        results[tag] = {
            "model": mid,
            "n": n,
            "exact_rate": round(sum(r["exact"] for r in rows) / n, 3),
            "resolves_rate": round(sum(r["resolves"] for r in rows) / n, 3),
            "halluc_rate": round(sum((r["got"] is not None) and not r["exact"]
                                     for r in rows) / n, 3),
            "seconds": round(time.time() - t0, 1),
            "rows": rows,
        }
        print(tag, "exact", results[tag]["exact_rate"],
              "resolves", results[tag]["resolves_rate"],
              "halluc", results[tag]["halluc_rate"],
              "in", results[tag]["seconds"], "s", flush=True)
        del pipe
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    # consensus-but-wrong for the two smallest models
    small = [k for k in results if k.startswith(("0.5B", "1.5B"))]
    cons_wrong = 0
    if len(small) == 2:
        a, b = (results[small[0]]["rows"], results[small[1]]["rows"])
        for ra, rb in zip(a, b):
            if ra["got"] and ra["got"] == rb["got"] and not ra["exact"]:
                cons_wrong += 1
    summary = {
        "per_size": {k: {kk: vv for kk, vv in v.items() if kk != "rows"}
                     for k, v in results.items()},
        "consensus_but_wrong_0.5B_and_1.5B": cons_wrong,
        "n_fixtures": len(FIXTURES),
    }
    with open("/kaggle/working/anchor_hallucination_results.json", "w") as f:
        json.dump(results, f, indent=1)
    print("SUMMARY_JSON " + json.dumps(summary), flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    run()
