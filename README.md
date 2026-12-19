# Halden Credit: Complaint Desk Triage

Routes free-text customer complaints to one of eight desks, comparing a classical
model (TF-IDF plus logistic regression) with an LLM prompted per complaint.

## Run it

Needs Python 3.12 and [uv](https://docs.astral.sh/uv/). Run from the repo folder.

```bash
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -r requirements.txt
cp -n .env.example .env        # add your own keys, only needed for new LLM calls
jupyter nbconvert --to notebook --execute --inplace halden.ipynb
```

To work interactively, open `halden.ipynb` and choose the `.venv` kernel.
The notebook makes no LLM calls unless `RUN_CONNECTION_TEST` is set to `True`.

## Files

| File | Purpose |
|---|---|
| `halden.ipynb` | The analysis. All settings are in the first code cell. |
| `llm_client.py` | Calls the LLM providers and logs every attempt. |
| `tracking.py` | Sets up MLflow so the logged runs still open after cloning. |
| `mlflow.db`, `mlartifacts/` | The logged runs and their files. Created when the notebook runs. |
| `memo.md` | The one-page case study and recommendation. |
| `attacks.json` | The six attack complaints and their targets. |
| `attacks_unseen.json` | Eight further attacks, used only to test the input screen. |
| `model_card.md` | Intended use, limits and known failures of the recommended router. |
| `gate.md` | The LLM task gate: prompt, response, critique and correction. |
| `logs/llm_calls.jsonl` | Created on the first call: prompts, responses, latency and tokens. |
| `eval40.csv` | The 40 evaluation complaints, five per desk. |
| `halden_data_pack/` | The data supplied with the project. |

## See the logged runs

```bash
mlflow ui --backend-store-uri sqlite:///mlflow.db
```

Then open http://127.0.0.1:5000 and choose the `halden-router` experiment.

## Evaluation set

`eval40.csv` is included, so you don't need the learner ID to run the project. The ID
is an email address, so it is kept in `.env` and sent to the TA instead of published here.
To redraw the file with the ID:

```bash
python -I halden_data_pack/make_eval40.py halden_data_pack/eval_pool.csv "<learner ID>" eval40.csv
```

## LLM provider limits

Read from each provider's limits screen.

| Provider | Model | Requests per day | Date checked |
|---|---|---|---|
| Google AI Studio | `gemini-3.5-flash-lite` | about 150,000 (read from a chart) | 2026-12-19 |
| Groq | `openai/gpt-oss-120b` | 100 | 2026-12-19 |

Groq also allows 10 requests and 8,000 tokens a minute, so `llm_client.py` leaves
10 seconds between Groq calls.
