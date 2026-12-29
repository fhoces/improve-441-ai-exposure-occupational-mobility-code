"""Made-up input folders laid out like the real ones (never real data).

  python3 test/make_fake.py hand <dir>     a small file with every share known by hand (test/test_all.py)
  python3 test/make_fake.py big <dir> [seed]  12 quarters drawn from planted transition probabilities (planted.json)

LFS files: one tab-delimited file per quarter, named as the UK Data Service names them (lfsp_od14_eul.tab), upper-case
columns in the LFS order, -8 for no answer and -9 for does not apply, children and the retired included, five waves per
household. Education is HIQUL11D up to 2014 and HIQUL15D from 2015 (codes 1 degree, 2 higher education, 3 GCE A level,
4 GCSE, 5 other, 6 none, 7 don't know).
"""
import json
import os
import sys

import numpy as np
import pandas as pd

COLS = ["HSERIALP", "PERSNO", "THISWV", "AGE", "SEX", "GOVTOF", "ILODEFR", "INECAC05", "SOC10M", "EMPMON", "EDU", "PWT18"]
SEASON = {1: "jm", 2: "aj", 3: "js", 4: "od"}


def write_q(d, year, q, rows):
    df = pd.DataFrame(rows, columns=COLS)
    edu = "HIQUL15D" if year >= 2015 else "HIQUL11D"
    df = df.rename(columns={"EDU": edu})
    os.makedirs(os.path.join(d, "lfs"), exist_ok=True)
    df.to_csv(os.path.join(d, "lfs", f"lfsp_{SEASON[q]}{year % 100:02d}_eul.tab"), sep="\t", index=False)


def hand(d):
    pd.DataFrame({"ISCO08": [1111, 1112, 2111, 2112, 5111, 5112, 9111, 9112],
                  "AIOE": [1.5, 0.95, 0.7, 0.53, 0.1, 0.2, 0.3, 0.45],
                  "THETA": [0.9, 0.8, 0.1, 0.2, 0.5, 0.6, 0.3, 0.4]}).to_csv(os.path.join(d, "isco_scores.csv"), index=False)
    pd.DataFrame({"SOC2010": [1115, 1115, 1116, 2421, 2422, 2423, 6121, 6122, 9211, 9212],
                  "ISCO08": [1112, 1111, 1112, 2111, 2112, 2112, 5111, 5112, 9111, 9112]}).to_csv(
        os.path.join(d, "soc2010_isco08.csv"), index=False)
    # person: (hserial, persno, age0, age1, ilo0, ilo1, soc0, soc1, edu0, edu1)
    P = [
        (1001, 1, 40, 40, 1, 1, 2421, 1116, 1, 1),   # A1 college HELC -> HEHC
        (1001, 2, 41, 41, 1, 1, 2421, 2421, 1, 1),   # A6 college stayer, same household as A1
        (1002, 1, 30, 30, 1, 1, 2421, 1115, 1, 1),   # A2 college HELC -> HEHC (1115 -> lowest ISCO 1111)
        (1003, 1, 35, 35, 1, 1, 2421, 2422, 1, 1),   # A3 college HELC -> HELC (2111 -> 2112)
        (1004, 1, 50, 50, 1, 1, 2422, 9211, 1, 1),   # A4 college HELC -> LE
        (1005, 1, 45, 45, 1, 1, 2422, 2423, 1, 1),   # A5 SOC changes, ISCO 2112 both: not a switch
        (1006, 1, 67, 67, 1, 1, 2421, 1116, 1, 1),   # A7 aged 67: out of sample
        (1007, 1, 28, 28, 1, 1, 2421, 9212, 3, 1),   # A8 non-college at t-1, college at t: HELC -> LE
        (1007, 2, 8, 8, 4, 4, -9, -9, -9, -9),       # child
        (1008, 1, 33, 33, 1, 1, 6121, 6122, 4, 4),   # B1 non-college LE -> LE
        (1009, 1, 52, 52, 1, 1, 9211, 2421, 6, 6),   # B2 non-college LE -> HELC
        (1010, 1, 60, 60, 1, 1, 1116, 9212, 5, 5),   # B3 non-college HEHC -> LE
        (1011, 1, 25, 25, 1, 2, 2421, -9, 1, 1),     # B4 unemployed at t
        (1013, 1, 38, 38, 1, 1, 2421, -8, 1, 1),     # B6 occupation no answer at t
        (1014, 1, 44, 44, 1, 1, 2421, 1116, -8, -8), # B7 education no answer
    ]
    q0, q1 = [], []
    for i, (h, p, a0, a1, i0, i1, s0, s1, e0, e1) in enumerate(P):
        q0.append([h, p, 2, a0, 1 + i % 2, 1 + i % 12, i0, 1 if i0 == 1 else 8, s0, 60 if i0 == 1 else -9, e0, 1500.0])
        q1.append([h, p, 3, a1, 1 + i % 2, 1 + i % 12, i1, 1 if i1 == 1 else 8, s1, 1 if i1 == 1 else -9, e1, 1500.0])
    q0.append([1012, 1, 2, 47, 2, 5, 1, 1, 2421, 60, 1, 1500.0])  # B5 seen at t-1 only
    write_q(d, 2014, 4, q0)
    write_q(d, 2015, 1, q1)


def big(d, seed=1):
    rng = np.random.default_rng(seed)
    n_isco = 120
    isco = np.sort(rng.choice(np.arange(1000, 9700), n_isco, replace=False))
    aioe = rng.normal(0, 1, n_isco)
    theta = rng.uniform(0.3, 0.8, n_isco)
    sc = pd.DataFrame({"ISCO08": isco, "AIOE": aioe, "THETA": theta})
    he, hc = aioe > np.median(aioe), theta > np.median(theta)
    cat = np.where(~he, "LE", np.where(hc, "HEHC", "HELC"))
    sc.to_csv(os.path.join(d, "isco_scores.csv"), index=False)
    # UK SOC codes: 150, each maps to 1 to 3 ISCO codes; its category is that of its lowest ISCO code
    soc = np.sort(rng.choice(np.arange(1111, 9300), 150, replace=False))
    rows, soc_isco = [], {}
    order = rng.permutation(np.r_[np.arange(n_isco), rng.integers(0, n_isco, 30)])
    for k, s_ in enumerate(soc):
        first = isco[order[k]]
        extra = list(rng.choice(isco, rng.integers(0, 3), replace=False))
        codes = [first] + [x for x in extra if x != first]
        rows += [(s_, c) for c in codes]
        soc_isco[s_] = min(codes)
    pd.DataFrame(rows, columns=["SOC2010", "ISCO08"]).sample(frac=1, random_state=seed).to_csv(
        os.path.join(d, "soc2010_isco08.csv"), index=False)
    cat_of = dict(zip(isco, cat))
    soc_cat = {s_: cat_of[soc_isco[s_]] for s_ in soc}
    by_cat = {g: [s_ for s_ in soc if soc_cat[s_] == g] for g in ("HEHC", "HELC", "LE")}
    same = {}
    for s_ in soc:
        same.setdefault(soc_isco[s_], []).append(s_)
    G = ["HEHC", "HELC", "LE"]
    planted = {"College": {"HEHC": [0.67, 0.27, 0.06], "HELC": [0.34, 0.59, 0.07], "LE": [0.32, 0.28, 0.40]},
               "No College": {"HEHC": [0.50, 0.28, 0.22], "HELC": [0.22, 0.61, 0.17], "LE": [0.17, 0.16, 0.67]}}
    old = {g: [0.05, 0.15, 0.80] for g in G}  # workers 65 and over move mostly to LE
    p_switch = {"College": 0.13, "No College": 0.11}
    n_h, quarters = 7000, [(y, q) for y in (2014, 2015, 2016) for q in (1, 2, 3, 4)]
    # each household starts in a random wave offset; it is present for 5 consecutive quarters, then replaced
    people = {}
    hid = 100000001
    start = {}
    for h in range(n_h):
        start[h] = -int(rng.integers(0, 5))
    files = {k: [] for k in range(len(quarters))}
    for h in range(n_h):
        t0 = start[h]
        while t0 < len(quarters):
            hs = hid; hid += 7
            m = int(rng.integers(1, 5))
            persons = []
            for pn in range(1, m + 1):
                age = int(rng.integers(0, 85))
                col = rng.random() < 0.37
                edu = 1 if col else int(rng.choice([2, 3, 4, 5, 6]))
                emp = 16 <= age <= 74 and rng.random() < (0.8 if age < 65 else 0.25)
                g = G[int(rng.choice(3, p=[0.35, 0.32, 0.33] if col else [0.15, 0.30, 0.55]))]
                s_ = int(rng.choice(by_cat[g])) if emp else -9
                persons.append(dict(pn=pn, age=age, edu=edu, emp=emp, soc=s_, sex=int(rng.integers(1, 3))))
            for w in range(5):
                t = t0 + w
                if 0 <= t < len(quarters):
                    for pr in persons:
                        if pr["age"] < 16:
                            ilo, inec, s_, em, ed = 4, -9, -9, -9, -9
                        elif pr["emp"]:
                            ilo, inec, s_, em = 1, 1, pr["soc"], 24
                            ed = pr["edu"] if rng.random() > 0.01 else -8
                            if rng.random() < 0.005:
                                s_ = -8
                        else:
                            ilo = 2 if rng.random() < 0.15 else 3
                            inec, s_, em, ed = (7 if ilo == 2 else 9), -9, -9, pr["edu"]
                        files[t].append([hs, pr["pn"], w + 1, pr["age"], pr["sex"], 1 + hs % 12, ilo, inec, s_, em,
                                         ed, round(float(rng.uniform(400, 2600)), 1)])
                # move to next quarter
                for pr in persons:
                    if pr["emp"] and pr["age"] >= 16:
                        e = "College" if pr["edu"] == 1 else "No College"
                        if rng.random() < p_switch[e]:
                            g0 = soc_cat[pr["soc"]]
                            probs = old[g0] if pr["age"] >= 65 else planted[e][g0]
                            g1 = G[int(rng.choice(3, p=probs))]
                            cand = [x for x in by_cat[g1] if soc_isco[x] != soc_isco[pr["soc"]]]
                            pr["soc"] = int(rng.choice(cand))
                        elif rng.random() < 0.05 and len(same[soc_isco[pr["soc"]]]) > 1:
                            # a new UK SOC code within the same ISCO-08 code: not a switch at ISCO-08
                            pr["soc"] = int(rng.choice([x for x in same[soc_isco[pr["soc"]]] if x != pr["soc"]]))
                        elif rng.random() < 0.03:
                            pr["emp"] = False
                    if rng.random() < 0.25:
                        pr["age"] += 1
            t0 += 5  # the slot is refilled by a new household after its five waves
    for k, (y, q) in enumerate(quarters):
        write_q(d, y, q, files[k])
    json.dump({"planted": planted, "groups_order": G, "note": "under-65 matrices; 65+ go mostly to LE"},
              open(os.path.join(d, "planted.json"), "w"), indent=1)


if __name__ == "__main__":
    kind, d = sys.argv[1], sys.argv[2]
    os.makedirs(d, exist_ok=True)
    hand(d) if kind == "hand" else big(d, int(sys.argv[3]) if len(sys.argv) > 3 else 1)
