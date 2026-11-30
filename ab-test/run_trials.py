"""Runs the AI-visitor A/B test described in ab-test-plan.md.

Each trial is a brand-new, single-turn Claude Code session in print mode:
same model, same system prompt, tools turned off, no user or project settings
loaded, no session saved, so no trial can see any other trial. The only thing that changes between trials is
the page text (version A or B), taken from the pre-committed assignments.csv.
Every raw output is written to results.jsonl before anything is parsed.

Usage (from the repo root):  python3 ab-test/run_trials.py
"""
import csv, json, re, subprocess, datetime, pathlib

HERE = pathlib.Path(__file__).parent
MODEL = "claude-haiku-5-5"
SYSTEM = "You are a helpful assistant."
PROMPT = (HERE / "prompt.txt").read_text()
PAGES = {v: (HERE / f"page_{v}.txt").read_text().strip() for v in "AB"}
OUT = HERE / "results.jsonl"

done = set()
if OUT.exists():
    done = {json.loads(l)["trial"] for l in OUT.read_text().splitlines() if l.strip()}

for row in csv.DictReader(open(HERE / "assignments.csv")):
    trial, version = int(row["trial"]), row["version"]
    if trial in done:
        continue
    prompt = PROMPT.replace("{PAGE}", PAGES[version])
    started = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    proc = subprocess.run(
        ["claude", "-p", prompt, "--model", MODEL, "--tools", "",
         "--setting-sources", "", "--exclude-dynamic-system-prompt-sections",
         "--system-prompt", SYSTEM, "--no-session-persistence",
         "--output-format", "json"],
        capture_output=True, text=True, cwd="/tmp", timeout=300,
    )
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        data = {"result": proc.stdout, "is_error": True, "stderr": proc.stderr}
    text = data.get("result", "")
    m = re.search(r"Rating:\s*([1-7])\b", text)
    record = {
        "trial": trial, "version": version, "started": started,
        "model_requested": MODEL, "models_used": list(data.get("modelUsage", {}).keys()),
        "is_error": data.get("is_error", False),
        "rating": int(m.group(1)) if m else None,
        "raw_output": text,
    }
    with OUT.open("a") as f:
        f.write(json.dumps(record) + "\n")
    print(trial, version, record["rating"], record["models_used"], flush=True)
