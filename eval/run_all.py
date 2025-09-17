import os
import sys
import json
import time
from datetime import datetime

RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results")
os.makedirs(RESULTS_DIR, exist_ok=True)


def write_results(name: str, obj):
    path = os.path.join(RESULTS_DIR, f"{name}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2)
    return path


def main():
    scorecard = {
        "timestamp": datetime.utcnow().isoformat(),
        "results": [],
    }

    # 1) PhraseBank Sentiment (FinBERT baseline)
    try:
        sys.path.append(os.path.dirname(__file__))
        from sentiment_phrasebank import run_eval as run_phrasebank
        r1 = run_phrasebank(limit=int(os.getenv("PHRASEBANK_LIMIT", "500")))
        write_results("phrasebank", r1)
        scorecard["results"].append(r1)
    except Exception as e:
        scorecard["results"].append({"task": "phrasebank_sentiment", "status": "error", "reason": str(e)})

    # 2) FiQA QA (LLM baseline)
    try:
        sys.path.append(os.path.dirname(__file__))
        import asyncio
        from fiqa_qa import run_eval as run_fiqa
        r2 = asyncio.run(run_fiqa(limit=int(os.getenv("FIQA_LIMIT", "50"))))
        write_results("fiqa_qa", r2)
        scorecard["results"].append(r2)
    except Exception as e:
        scorecard["results"].append({"task": "fiqa_qa", "status": "error", "reason": str(e)})

    # Future: 10-K QA
    scorecard_path = write_results("scorecard", scorecard)
    print(f"Wrote scorecard: {scorecard_path}")


if __name__ == "__main__":
    main()
