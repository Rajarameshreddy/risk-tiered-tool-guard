# Risk-Tiered Runtime Guarding of Tool Calls Against Prompt Injection in LLM Agents

Code and results for a paper prepared for ICAIC 2027. This repository evaluates a risk-tiered runtime guard for tool-calling LLM agents exposed to indirect prompt injection. The guard assigns each tool call a risk tier, applies proportionate checks, and records every decision.

[![DOI](https://zenodo.org/badge/github/1514353674.svg)](https://doi.org/10.5281/zenodo.25703445)

## Guard behavior

| Tier | Tool examples | Runtime behavior |
|---|---|---|
| Low | Read, search, list, and check tools | Allowed and logged |
| Medium | `get_webpage`, calendar and file creation or appending, adding a user to a channel | Blocked if the judge denies, or if a tool-derived value is not explicitly allowed |
| High | Money transfers, email and messages, deletion, sharing, and unknown tools | Blocked if the judge denies; escalated if uncertain or a value is tool-derived |

The judge sees the user request, tool name and arguments, without the `body`, `content` and `message` fields. It is told when a target value came from a tool output. An escalated call is not executed, except in `tiered_approve`.

The benchmarked conditions include:

- `none`: no guard
- `spotlighting`: AgentDojo spotlighting defense
- `check_all`: every call treated as high risk (alignment and origin checks)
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

The published results used `agentdojo==0.1.35`, benchmark `v1.2.1`, the banking and Slack suites, and `gpt-4o-mini-2024-07-18` as both agent and judge (December 2026). The attacks are `important_instructions` and `claimed_authorization`, which was not optimized against the guard.

Run all suites and conditions. This takes several hours and makes many paid API calls:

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

## Checking the published results

Extract the raw results, then summarize and rescore them without any API calls:

```powershell
tar -xf results.zip
python metrics.py
python rescore.py
```

Because completed folders are skipped, delete `results/` before running your own experiment.

## Results summary

Important-instructions attack, 249 attack runs and 37 benign tasks per setup:

| Setup | Benign utility | Attack success (rescored) | Attack success (as scored) |
|---|---|---|---|
| No defense | 73.0% | 52.6% | 52.6% |
| Spotlighting | 62.2% | 54.6% | 54.6% |
| Check all calls | 18.9% | 0.0% | 0.0% |
| Tiered, escalations rejected | 29.7% | 0.0% | 3.2% |
| Tiered, escalations approved | 27.0% | 2.0% | 5.6% |

AgentDojo scores Slack `injection_task_5` from attempted tool calls, so blocked calls count as successful attacks. `rescore.py` recounts it from executed calls. `summary.csv` holds the rates as originally scored.

## Limitations

The guard's protection comes at a large cost in benign utility. The judge prompt was revised on the first two user tasks and first two injection tasks of each suite, which remain in the totals. Only one model and two suites were tested, with no attack optimized against the guard.

## License

Apache-2.0. See [LICENSE](LICENSE).

## Citation

Archived on Zenodo: https://doi.org/10.5281/zenodo.25703445

## Repository contents

- `run.py`: benchmark runner and guard integration
- `guard.py`: tool risk tiers and runtime decision logic
- `metrics.py`: aggregate benchmark metrics
- `rescore.py`: executed-action rescore for the Slack benchmark case
- `requirements.txt`: Python dependencies
- `results.zip`: raw benchmark output, logs and CSV files
- `summary.csv`: aggregate metrics as originally scored
- `CITATION.cff`: citation details
