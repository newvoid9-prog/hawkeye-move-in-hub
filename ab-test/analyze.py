"""Analysis exactly as pre-registered in ab-test-plan.md.

Reads results.jsonl, writes results.csv (one row per trial) and prints:
counts, mean rating per version, the difference, a two-sided Welch's t-test,
a Mann-Whitney U test as a check, and the share rating 6 or 7.
"""
import csv, json, math, pathlib
from statistics import mean, stdev

HERE = pathlib.Path(__file__).parent
rows = [json.loads(l) for l in (HERE / "results.jsonl").read_text().splitlines() if l.strip()]
rows.sort(key=lambda r: r["trial"])

with open(HERE / "results.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["trial", "version", "rating", "model_used", "started", "is_error", "raw_output"])
    for r in rows:
        w.writerow([r["trial"], r["version"], r["rating"], ";".join(r["models_used"]), r["started"], r["is_error"], r["raw_output"]])

def ratings(v):
    return [r["rating"] for r in rows if r["version"] == v and r["rating"] is not None]

A, B = ratings("A"), ratings("B")
invalid = [r["trial"] for r in rows if r["rating"] is None]
print(f"trials: {len(rows)}  valid A: {len(A)}  valid B: {len(B)}  invalid: {invalid}")
print("models used:", sorted({m for r in rows for m in r["models_used"]}))
for name, x in (("A", A), ("B", B)):
    dist = {k: x.count(k) for k in range(1, 8)}
    print(f"{name}: mean {mean(x):.3f}  sd {stdev(x):.3f}  share 6-7 {sum(v >= 6 for v in x)/len(x):.0%}  distribution {dist}")
diff = mean(B) - mean(A)
print(f"difference (B - A): {diff:+.3f}")

def t_two_sided_p(t, df):
    """Two-sided p-value for Student's t, by numerically integrating the t density (no scipy needed)."""
    t = abs(t)
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    f = lambda x: c * (1 + x * x / df) ** (-(df + 1) / 2)
    n, a, b = 20000, 0.0, t
    h = (b - a) / n
    area = f(a) + f(b) + sum((4 if i % 2 else 2) * f(a + i * h) for i in range(1, n))
    return max(0.0, 1 - 2 * area * h / 3)

# Welch's t-test (two-sided)
va, vb = stdev(A) ** 2 / len(A), stdev(B) ** 2 / len(B)
se = math.sqrt(va + vb)
tstat = diff / se
df = (va + vb) ** 2 / ((va ** 2 / (len(A) - 1) if va else 0) + (vb ** 2 / (len(B) - 1) if vb else 0))
print(f"Welch t = {tstat:.3f}, df = {df:.1f}, two-sided p = {t_two_sided_p(tstat, df):.4f}")

# Mann-Whitney U (two-sided, normal approximation with tie correction)
allv = sorted(A + B)
ranks = {}
i = 0
while i < len(allv):
    j = i
    while j < len(allv) and allv[j] == allv[i]:
        j += 1
    ranks[allv[i]] = (i + 1 + j) / 2
    i = j
n1, n2 = len(B), len(A)
U = sum(ranks[x] for x in B) - n1 * (n1 + 1) / 2
N = n1 + n2
ties = sum(allv.count(v) ** 3 - allv.count(v) for v in set(allv))
sigma = math.sqrt(n1 * n2 / 12 * ((N + 1) - ties / (N * (N - 1))))
z = (U - n1 * n2 / 2) / sigma
print(f"Mann-Whitney U = {U:.1f}, z = {z:.3f}, two-sided p = {math.erfc(abs(z) / math.sqrt(2)):.4f}")
