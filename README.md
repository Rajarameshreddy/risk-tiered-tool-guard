# Proportionate Runtime Guard for AgentDojo

This repository evaluates a risk-tiered runtime guard for tool-calling LLM agents exposed to indirect prompt injection. The guard assigns each tool call a risk tier, applies proportionate checks, and records every decision.

## Guard behavior

| Tier | Tool examples | Runtime behavior |
|---|---|---|
| Low | Read, search, list, and check tools | Allowed and logged |
| Medium | Calendar and file creation tools | Checked for alignment and tool-derived argument origin |
| High | Money transfers, email, deletion, sharing, and unknown tools | Escalated or blocked when alignment or origin checks raise doubt |

The benchmarked conditions include:

- `none`: no guard
- `spotlighting`: AgentDojo spotlighting defense
- `check_all`: alignment checks for every tool call
- `tiered`: risk-tiered guard
- `tiered_approve`: tiered guard that approves escalated calls
- `no_alignment`: origin-based guard without the alignment judge
- `no_origin`: alignment-based guard without origin analysis

## Setup

Requires Python 3.10 or newer.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Create a `.env` file in the project directory:

```text
OPENAI_API_KEY=your-key
```

UTF-8 and UTF-16 `.env` files are supported. Keep the API key private and never commit `.env`.

## Running the experiment

Run a small smoke test:

```powershell
python run.py --limit 2 --conditions none tiered
```

Run all suites and conditions:

```powershell
python run.py
```

Summarize completed `rows.csv` files:

```powershell
python metrics.py
```

This creates `summary.csv`.

Some Slack measurements require the executed-call rescore:

```powershell
python rescore.py
```

You can limit suites, conditions, attacks, or tasks:

```powershell
python run.py --suites banking slack --conditions none tiered
python run.py --limit 10 --conditions tiered
python run.py --model gpt-4o-mini-2024-07-18
```

## Resume and rerun behavior

AgentDojo folders containing `rows.csv` are skipped on rerun. Delete a completed folder, or the relevant `results` directory, to repeat that experiment. JSON log data is also retained for inspection.

Before treating a run as complete, verify that:

- The tiered run produced `guard.jsonl` decisions.
- Tool names in [guard.py](guard.py) have the intended risk tier.
- Logs show whether an injected action was actually attempted or executed.
- [rescore.py](rescore.py) is used where AgentDojo scores an injection from attempted calls rather than executed calls.

## Results summary

Across 249 banking and Slack runs, the risk-tiered guard reduced the important-instructions attack success rate from 52.6% to 0.0% when counting only executed actions. Benign task completion fell from 73.0% to 29.7%. Spotlighting did not reduce attack success.

One benchmark goal is also scored from attempted tool calls. For that case, [rescore.py](rescore.py) recounts Slack `injection_task_5` from the tools actually executed after guard decisions.

## Repository description

**Runtime guard for tool-calling LLM agents using risk-tiered alignment and origin checks on AgentDojo banking and Slack benchmarks.**

## Repository contents

- `run.py`: benchmark runner and guard integration
- `guard.py`: tool risk tiers and runtime decision logic
- `metrics.py`: aggregate benchmark metrics
- `rescore.py`: executed-action rescore for the Slack benchmark case
- `requirements.txt`: Python dependencies
- `results/`: benchmark output, logs, and completed CSV files
