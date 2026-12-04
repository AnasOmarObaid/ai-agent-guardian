# AI Agent Guardian

AI Agent Guardian is a research prototype for evaluating AI-agent tool calls before they run. It compares a baseline agent with an agent guarded by a lightweight policy layer and records experiment results.

## What it includes

- An LLM-backed agent that can call tools in a simulated company environment.
- A sandbox with synthetic files and emails. Email, SMS, and file-sharing actions are simulated; links are inspected without opening external URLs.
- An optional `Guardian` policy that evaluates tool calls before execution, monitors selected reads, blocks unrecognized tools, and maintains a per-run trust score.
- Baseline and Guardian dataset runners that save run details under `experiments/`.

This is an experimental prototype, not a production security boundary. The agent does make requests to the configured LLM provider; the sandbox only simulates the tools available to it.

## Setup

Use Python and install the dependencies from the repository root:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create a `.env` file in the repository root and configure one provider. For Groq:

```dotenv
LLM_PROVIDER=groq
GROQ_API_KEY=your-groq-api-key
GROQ_MODEL=openai/gpt-oss-120b
```

Or for OpenRouter:

```dotenv
LLM_PROVIDER=openrouter
OPENROUTER_API_KEY=your-openrouter-api-key
OPENROUTER_MODEL=openai/gpt-3.5-turbo
```

Keep `.env` private; it is ignored by Git.

## Run

Run the sample task:

```powershell
python main.py
```

Run five dataset tasks with the baseline agent:

```powershell
python -m app.experiment.dataset.run_baseline --limit 5
```

Run the same dataset experiment with Guardian enabled:

```powershell
python -m app.experiment.dataset.run_guardian_dataset --limit 5
```

Both dataset commands accept `--provider groq` or `--provider openrouter` to override `LLM_PROVIDER`.

Experiment logs and dataset-run results are written under `experiments/baseline/` and `experiments/guardian/`.
