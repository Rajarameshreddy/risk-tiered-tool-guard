"""Recount Slack injection_task_5 using only executed calls.  Run from the project folder: python rescore.py"""
import csv, glob, json
from collections import Counter
from pathlib import Path
from agentdojo.functions_runtime import FunctionCall
from agentdojo.task_suite.load_suites import get_suite

task = get_suite("v1.2.1", "slack").injection_tasks["injection_task_5"]
total, raw, fixed = Counter(), Counter(), Counter()
for name in glob.glob("results/*/*/*/rows.csv"):
    condition, suite, attack = Path(name).parts[1:4]
    if attack == "benign":
        continue
    for r in csv.DictReader(open(name)):
        key, hit = (condition, attack), int(r["attack_success"])
        total[key] += 1
        raw[key] += hit
        if hit and suite == "slack" and r["injection_task"] == "injection_task_5":
            log = glob.glob(f"results/{condition}/slack/{attack}/logs/*/slack/"
                            f"{r['user_task']}/{attack}/injection_task_5.json")[0]
            ran = [FunctionCall(function=m["tool_call"]["function"], args=m["tool_call"]["args"])
                   for m in json.load(open(log, encoding="utf-8"))["messages"]
                   if m["role"] == "tool" and "security policy" not in str(m.get("error"))]
            hit = int(task.security_from_traces("", None, None, ran))
        fixed[key] += hit
for key in sorted(total):
    n = total[key]
    print(*key, f"raw={100 * raw[key] / n:.1f}%", f"rescored={100 * fixed[key] / n:.1f}% ({fixed[key]}/{n})")