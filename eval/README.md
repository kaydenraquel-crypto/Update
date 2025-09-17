SuperNova Evaluation Harness

This folder contains lightweight scripts to benchmark core capabilities:

- Sentiment classification on Financial PhraseBank (FinBERT baseline)
- Short finance QA on FiQA (LLM baseline)
- 10-K QA scaffolding (local docs, optional)

Prerequisites
- Python deps: `pip install -r requirements_enhanced_ai.txt`
- Optional: set up a local LLM runtime (recommended):
  - Ollama: `ollama pull llama3.1:8b-instruct`
  - Env: `SUPER_NOVA_LLM_PROVIDER=ollama`, `SUPER_NOVA_LLM_MODEL=llama3.1:8b-instruct`

Run all evals
- `python eval/run_all.py`
  - Creates `eval/results/scorecard.json` with metrics and timestamps.

Notes
- If datasets cannot be downloaded automatically, scripts will skip that eval and explain how to provide local files.
- 10-K QA: place documents under `data/10k_samples/` and questions in `data/10k_samples/questions.jsonl`.

