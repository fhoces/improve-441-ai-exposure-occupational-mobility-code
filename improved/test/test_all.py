"""Tests of the build on made-up files. python3 test/test_all.py [<code folder>]

Exit 0 when every test passes, 1 otherwise. Prints one line per check (pair of numbers, passed or failed).
"""
import json
import math
import os
import subprocess
import sys
import tempfile

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, "..", "code")
results = []


def check(name, got, want, ok):
    results.append((name, got, want, ok))
    print(f"{'passed' if ok else 'FAILED'}\t{name}\tours={got}\texpected={want}")


def run(inp, out):
    r = subprocess.run([sys.executable, os.path.join(CODE, "run_all.py"), inp, out], capture_output=True, text=True)
    return r


def table(out):
    t = pd.read_csv(os.path.join(out, "shares.csv"))
    return {(e, f, k): s for e, f, k, s in t[["education", "from", "to", "share"]].itertuples(index=False)}, t


tmp = tempfile.mkdtemp()
# T1: hand-made file, every share known
subprocess.run([sys.executable, os.path.join(HERE, "make_fake.py"), "hand", os.path.join(tmp, "h")], check=True)
r = run(os.path.join(tmp, "h"), os.path.join(tmp, "h", "out"))
if r.returncode != 0:
    check("T1 hand file runs", r.stderr.strip()[-200:], "exit 0", False)
else:
    sh, _ = table(os.path.join(tmp, "h", "out"))
    want = {("College", "HELC", "HEHC"): 0.5, ("College", "HELC", "HELC"): 0.25, ("College", "HELC", "LE"): 0.25,
            ("No College", "HELC", "LE"): 1.0, ("No College", "LE", "LE"): 0.5, ("No College", "LE", "HELC"): 0.5,
            ("No College", "HEHC", "LE"): 1.0}
    for k, v in want.items():
        got = sh.get(k, float("nan"))
        check("T1 hand " + "/".join(k), round(got, 6), v, abs(got - v) < 1e-9)
    empty = [k for k in sh if k[0] == "College" and k[1] in ("HEHC", "LE")]
    check("T1 hand College from HEHC and LE have no switch (blank)", sum(not math.isnan(sh[k]) for k in empty), 0,
          all(math.isnan(sh[k]) for k in empty))
    c = dict(l.rstrip("\n").split("\t") for l in open(os.path.join(tmp, "h", "out", "counts.txt")))
    check("T1 hand pairs kept", c["pairs_in_sample_with_category"], "11", c["pairs_in_sample_with_category"] == "11")
    check("T1 hand switches", c["switches"], "9", c["switches"] == "9")
    check("T1 hand switches without education", c["switches_education_missing"], "1", c["switches_education_missing"] == "1")
    cats = pd.read_csv(os.path.join(tmp, "h", "out", "categories.csv")).set_index("ISCO08")["CAT"].to_dict()
    wantc = {1111: "HEHC", 1112: "HEHC", 2111: "HELC", 2112: "HELC", 5111: "LE", 5112: "LE", 9111: "LE", 9112: "LE"}
    check("T1 hand categories of the 8 codes", sum(cats.get(k) == v for k, v in wantc.items()), 8, cats == wantc)

# T2: 12 made-up quarters drawn from planted probabilities, recovered within 4 standard errors
subprocess.run([sys.executable, os.path.join(HERE, "make_fake.py"), "big", os.path.join(tmp, "b"), "7"], check=True)
r = run(os.path.join(tmp, "b"), os.path.join(tmp, "b", "out"))
if r.returncode != 0:
    check("T2 big file runs", r.stderr.strip()[-200:], "exit 0", False)
else:
    sh, t = table(os.path.join(tmp, "b", "out"))
    pl = json.load(open(os.path.join(tmp, "b", "planted.json")))
    G = pl["groups_order"]
    n = t.groupby(["education", "from"])["n_switches"].sum().to_dict()
    for e in ("College", "No College"):
        for f in G:
            for j, k in enumerate(G):
                p = pl["planted"][e][f][j]
                se = math.sqrt(p * (1 - p) / n[(e, f)])
                got = sh[(e, f, k)]
                check(f"T2 big {e}/{f}/{k} (n={n[(e, f)]}, 4 SE={4 * se:.3f})", round(got, 4), p, abs(got - p) < 4 * se)
    sums = t.groupby(["education", "from"])["share"].sum()
    check("T2 big shares add up to one in each group", round(sums.min(), 9), 1.0, (sums - 1).abs().max() < 5e-6)  # shares written at six decimals

# T3: a missing input stops with a message
os.makedirs(os.path.join(tmp, "empty"))
r = run(os.path.join(tmp, "empty"), os.path.join(tmp, "empty", "out"))
check("T3 missing input stops", r.returncode, "nonzero, message 'input missing'", r.returncode != 0 and "input missing" in r.stderr)

bad = [x for x in results if not x[3]]
print(f"{len(results) - len(bad)} of {len(results)} checks passed")
sys.exit(1 if bad else 0)
