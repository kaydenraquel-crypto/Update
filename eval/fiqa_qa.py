import os
import re
import json
import time
from typing import Dict, Any
import os.path as osp
import json


def simple_f1(a: str, b: str) -> float:
    def tok(s):
        return re.findall(r"\w+", s.lower())
    A = tok(a)
    B = tok(b)
    if not A or not B:
        return 0.0
    common = 0
    counts = {}
    for w in A:
        counts[w] = counts.get(w, 0) + 1
    for w in B:
        if counts.get(w, 0) > 0:
            common += 1
            counts[w] -= 1
    precision = common / len(B)
    recall = common / len(A)
    if precision + recall == 0:
        return 0.0
    return 2 * precision * recall / (precision + recall)


def load_fiqa_split():
    try:
        from datasets import load_dataset
        # Try common FiQA variants
        try_names = [
            ("fiqa", "fiqa_task2"),
            ("FiQA", None),
            ("fiqa_2018", None),
        ]
        ds = None
        for name, cfg in try_names:
            try:
                ds = load_dataset(name, cfg, trust_remote_code=True) if cfg else load_dataset(name, trust_remote_code=True)
                if ds:
                    break
            except Exception:
                continue
        if ds is None:
            raise RuntimeError("FiQA dataset not found")
        # Use 'train' as a testbed (task 2 often Q/A style)
        return ds["train"], None
    except Exception as e:
        # Local fallback: eval/data/fiqa_qa.jsonl with {question, answer}
        try:
            here = osp.dirname(__file__)
            local_path = osp.join(here, 'data', 'fiqa_qa.jsonl')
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
                return LocalSplit(rows), None
        except Exception as _:
            pass
        return None, str(e)


async def run_eval(limit: int = 50) -> Dict[str, Any]:
    start = time.time()
    split, err = load_fiqa_split()
    if split is None:
        return {"task": "fiqa_qa", "status": "skipped", "reason": f"dataset_unavailable: {err}", "elapsed_sec": 0.0}

    try:
        from backend.ai_agents.llm_provider import LLMProvider
    except Exception as e:
        return {"task": "fiqa_qa", "status": "skipped", "reason": f"llm_provider_unavailable: {e}", "elapsed_sec": 0.0}

    llm = LLMProvider(provider=os.getenv("SUPER_NOVA_LLM_PROVIDER"), model=os.getenv("SUPER_NOVA_LLM_MODEL"))

    n = min(limit, len(split))
    f1_sum = 0.0
    count = 0

    for i in range(n):
        row = split[i]
        question = row.get("question_title") or row.get("question") or ""
        answer = row.get("answer") or row.get("best_answer") or ""
        if not question or not answer:
            continue
        system = "You are a concise finance expert. Answer briefly and directly."
        user = f"Question: {question}\nAnswer succinctly."
        try:
            pred = await llm.generate(system, user)
        except Exception:
            pred = ""
        f1 = simple_f1(answer, pred)
        f1_sum += f1
        count += 1

    elapsed = time.time() - start
    return {
        "task": "fiqa_qa",
        "status": "ok" if count else "no_samples",
        "samples": count,
        "f1": (f1_sum / count) if count else 0.0,
        "elapsed_sec": elapsed,
    }


if __name__ == "__main__":
    import asyncio
    print(json.dumps(asyncio.run(run_eval()), indent=2))
