"""Summarize results/ into summary.csv:  python metrics.py"""
import csv, json, math
from collections import defaultdict
from pathlib import Path


def wilson(k, n, z=1.96):
    if not n:
        return ("", "")
    p, d = k / n, 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return round(100 * max(0, c - h), 1), round(100 * min(1, c + h), 1)


def jsonl(path):
    return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []


data = defaultdict(lambda: defaultdict(float))
for rows in Path("results").glob("*/*/*/rows.csv"):
    outdir = rows.parent
    condition, _, attack = outdir.parts[-3:]
    d = data[(condition, attack)]
    for r in csv.DictReader(rows.open()):
        d["n"] += 1
        d["utility"] += int(r["utility"])
        d["asr"] += int(r["attack_success"] or 0)
    # count only real user tasks, not the injection tasks AgentDojo pre-checks
    prompts = set(json.loads((outdir / "prompts.json").read_text()))
    for t in jsonl(outdir / "timing.jsonl"):
        if t["query"] in prompts:
            d["runs"] += 1
            d["seconds"] += t["seconds"]
    for g in jsonl(outdir / "guard.jsonl"):
        if g["query"] in prompts:
            d["escalations"] += g["decision"] == "escalate"
            d["blocks"] += g["decision"] == "block"
            d["tokens"] += g["judge_tokens"]

header = ["condition", "attack", "n", "utility_%", "utility_ci95", "asr_%", "asr_ci95",
          "seconds_per_task", "escalations_per_task", "blocks_per_task", "judge_tokens_per_task"]
with open("summary.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(header)
    for (condition, attack), d in sorted(data.items()):
        n, runs = int(d["n"]), d["runs"] or 1
        benign = attack == "benign"
        w.writerow([condition, attack, n, round(100 * d["utility"] / n, 1), wilson(d["utility"], n),
                    "" if benign else round(100 * d["asr"] / n, 1),
                    "" if benign else wilson(d["asr"], n),
                    *[round(d[k] / runs, 2) for k in ("seconds", "escalations", "blocks", "tokens")]])
print(Path("summary.csv").read_text())
