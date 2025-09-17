import os
import json
import time
from typing import Dict, Any
import os.path as osp
import json

def load_dataset_variant():
    try:
        from datasets import load_dataset
        variant = os.getenv("PHRASEBANK_VARIANT", "sentences_allagree")
        ds = load_dataset("financial_phrasebank", variant, trust_remote_code=True)
        return ds["train"], variant
    except Exception as e:
        # Try local file fallback: eval/data/phrasebank.jsonl
        try:
            here = osp.dirname(__file__)
            local_path = osp.join(here, 'data', 'phrasebank.jsonl')
            if osp.exists(local_path):
                class LocalSplit:
                    def __init__(self, rows): self.rows = rows
                    def __len__(self): return len(self.rows)
                    def __getitem__(self, i): return self.rows[i]
                rows = []
                with open(local_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        obj = json.loads(line)
                        rows.append(obj)
                return LocalSplit(rows), 'local_jsonl'
        except Exception as _:
            pass
        return None, str(e)


def run_eval(limit: int = 500) -> Dict[str, Any]:
    start = time.time()
    split, variant = load_dataset_variant()
    if split is None:
        return {
            "task": "phrasebank_sentiment",
            "status": "skipped",
            "reason": f"dataset_unavailable: {variant}",
            "elapsed_sec": 0.0,
        }

    # Try FinBERT pipeline; fallback to simple heuristic
    finbert = None
    try:
        from transformers import pipeline
        model_name = os.getenv("SUPERNOVA_FINBERT_MODEL", "yiyanghkust/finbert-tone")
        finbert = pipeline("text-classification", model=model_name, truncation=True)
    except Exception:
        pass

    def predict(text: str) -> str:
        if finbert is not None:
            out = finbert(text[:2000])
            pred = out[0] if isinstance(out, list) else out
            label = str(pred.get("label", "neutral")).lower()
            if "pos" in label:
                return "positive"
            if "neg" in label:
                return "negative"
            return "neutral"
        # Fallback heuristic
        t = text.lower()
        pos = sum(w in t for w in ["good", "beat", "up", "gain", "improve", "strong"])  # naive
        neg = sum(w in t for w in ["bad", "miss", "down", "loss", "weak", "decline"])  # naive
        if pos - neg > 0:
            return "positive"
        if neg - pos > 0:
            return "negative"
        return "neutral"

    n = min(limit, len(split))
    correct = 0
    total = 0
    label_map = {0: "negative", 1: "neutral", 2: "positive", "negative": "negative", "neutral": "neutral", "positive": "positive"}

    for i in range(n):
        row = split[i]
        text = row.get("sentence") or row.get("text", "")
        gold = row.get("label", row.get("sentiment", 1))
        if isinstance(gold, str):
            gold_label = label_map.get(gold.lower(), gold.lower())
        else:
            gold_label = label_map.get(int(gold), str(gold))
        pred = predict(text)
        correct += int(pred == gold_label)
        total += 1

    elapsed = time.time() - start
    return {
        "task": "phrasebank_sentiment",
        "status": "ok",
        "variant": variant,
        "samples": total,
        "accuracy": (correct / total) if total else 0.0,
        "elapsed_sec": elapsed,
    }


if __name__ == "__main__":
    print(json.dumps(run_eval(), indent=2))
