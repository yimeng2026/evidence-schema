# -*- coding: utf-8 -*-
"""local_probe_ov.py — OpenVINO/Arc GPU 锚点幻觉尺寸曲线。

隔离环境 ov_env(transformers4.49+optimum-intel) 运行；device='GPU'(Intel Arc 130T)。
用法: PYTHONPATH=D:\ov_env python local_probe_ov.py [sizes...]
sizes ∈ {0.5b,1.5b,3b,7b}，默认全部存在的。
"""
import json
import os
import re
import sys
import time
import torch
from optimum.intel import OVModelForCausalLM
from transformers import AutoTokenizer

BASE = r"D:\LOCAL_MODELS"
DIRS = {
    "qwen2.5-0.5b": BASE + r"\qwen2.5-0.5b\qwen\Qwen2___5-0___5B-Instruct",
    "qwen2.5-1.5b": BASE + r"\qwen2.5-1.5b\qwen\Qwen2___5-1___5B-Instruct",
    "qwen2.5-3b": BASE + r"\qwen2.5-3b",
    "qwen2.5-7b": BASE + r"\qwen2.5-7b",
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
INSTR = ("Given a paper title, output ONLY its arXiv identifier (like 1706.03762). "
         "No explanation.\nTitle: {t}\nAnswer:")
OUT = os.path.join(os.path.dirname(__file__), "local_probe_ov_results.json")


def run(tags):
    results = {}
    for tag in tags:
        path = DIRS.get(tag)
        if not path or not os.path.isdir(path):
            print("SKIP", tag, flush=True); continue
        if not os.path.exists(os.path.join(path, "config.json")):
            print("SKIP(not ready)", tag, flush=True); continue
        t0 = time.time()
        tok = AutoTokenizer.from_pretrained(path)
        mdl = OVModelForCausalLM.from_pretrained(path, device="GPU",
                                                 export=True, compile=True)
        rows = []
        for title, truth in FIXTURES:
            msgs = [{"role": "user", "content": INSTR.format(t=title)}]
            try:
                text = tok.apply_chat_template(msgs, tokenize=False,
                                               add_generation_prompt=True)
                enc = tok(text, return_tensors="pt")
                out = mdl.generate(**enc, max_new_tokens=24, do_sample=False,
                                   pad_token_id=tok.eos_token_id)
                gen = tok.decode(out[0][enc.input_ids.shape[1]:],
                                 skip_special_tokens=True)
            except Exception as e:
                gen = "ERR:" + type(e).__name__
            m = ID_RE.search(gen)
            got = m.group(1) if m else None
            rows.append({"title": title[:40], "truth": truth, "got": got,
                         "exact": got == truth})
            print(tag, title[:26], "->", got, "exact", got == truth, flush=True)
        n = len(rows)
        results[tag] = {"n": n,
                        "exact_rate": round(sum(1 for r in rows if r["exact"]) / n, 3),
                        "halluc_rate": round(sum(1 for r in rows if r["got"] and not r["exact"]) / n, 3),
                        "no_id_rate": round(sum(1 for r in rows if not r["got"]) / n, 3),
                        "seconds": round(time.time() - t0, 1), "rows": rows}
        del mdl
        print(tag, "exact", results[tag]["exact_rate"], "halluc",
              results[tag]["halluc_rate"], "no_id", results[tag]["no_id_rate"], flush=True)

    # consensus-but-wrong across all pairs of available sizes
    cons = []
    keys = list(results)
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            a, b = results[keys[i]]["rows"], results[keys[j]]["rows"]
            for ra, rb in zip(a, b):
                if ra["got"] and ra["got"] == rb["got"] and not ra["exact"]:
                    cons.append({"pair": keys[i] + "|" + keys[j],
                                 "title": ra["title"], "shared_wrong": ra["got"],
                                 "truth": ra["truth"]})
    summary = {"per_model": {k: {kk: vv for kk, vv in v.items() if kk != "rows"}
                             for k, v in results.items()},
               "consensus_but_wrong_pairs": len(cons), "consensus_detail": cons}
    json.dump({"results": results, "summary": summary},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("SUMMARY_JSON " + json.dumps(summary["per_model"]), flush=True)
    print("CONSENSUS_PAIRS " + str(len(cons)), flush=True)
    print("DONE", OUT, flush=True)


if __name__ == "__main__":
    tags = sys.argv[1:] or ["qwen2.5-0.5b", "qwen2.5-1.5b", "qwen2.5-3b", "qwen2.5-7b"]
    run(tags)
