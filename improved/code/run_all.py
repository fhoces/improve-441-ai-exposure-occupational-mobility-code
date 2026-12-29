"""One command: python3 code/run_all.py <inputs folder> [<out folder>]

<inputs folder> holds:
  lfs/                      UK LFS quarterly person files, tab-delimited, named as by the UK Data Service (lfsp_jm10_eul.tab ...)
  isco_scores.csv           ISCO08, AIOE, THETA (exposure and complementarity by ISCO-08 4-digit code)
  soc2010_isco08.csv        SOC2010, ISCO08 (UK SOC 2010 4-digit to ISCO-08 4-digit)
Writes shares.csv (Figure 2, UK panel), figure1_shares.csv (no split by education), counts.txt, categories.csv.
"""
import json
import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pipeline as P  # noqa: E402


def main(inp, out, settings_path=None):
    s = json.load(open(settings_path or os.path.join(HERE, "settings.json")))
    for f in ("lfs", "isco_scores.csv", "soc2010_isco08.csv"):
        if not os.path.exists(os.path.join(inp, f)):
            raise SystemExit(f"input missing: {os.path.join(inp, f)} (see the docstring of run_all.py)")
    os.makedirs(out, exist_ok=True)
    cat, (me, mc) = P.classify_isco(pd.read_csv(os.path.join(inp, "isco_scores.csv")), s)
    soc_isco = P.soc_to_isco(pd.read_csv(os.path.join(inp, "soc2010_isco08.csv")), s)
    counts = {"median_AIOE": me, "median_THETA": mc,
              "isco_codes_LE_HELC_HEHC": "/".join(str((cat == g).sum()) for g in ("LE", "HELC", "HEHC"))}
    df = P.load_lfs(os.path.join(inp, "lfs"), s)
    pairs = P.build_pairs(df, soc_isco, cat, s, counts)
    sh = P.shares(pairs, s, counts)
    sh.to_csv(os.path.join(out, "shares.csv"), index=False, float_format="%.6f")
    pairs2 = pairs.copy()
    pairs2["college_0"] = 1.0
    pairs2["college_1"] = 1.0
    f1 = P.shares(pairs2, s, {})
    f1 = f1[f1["education"] == "College"].drop(columns="education")
    f1.to_csv(os.path.join(out, "figure1_shares.csv"), index=False, float_format="%.6f")
    cat.rename("CAT").to_csv(os.path.join(out, "categories.csv"))
    main_row = sh[(sh["education"] == "College") & (sh["from"] == "HELC") & (sh["to"] == "HEHC")].iloc[0]
    counts["MAIN_college_HELC_to_HEHC"] = round(float(main_row["share"]), 6)
    counts["MAIN_n_switches_college_from_HELC"] = int(sh[(sh["education"] == "College") & (sh["from"] == "HELC")]["n_switches"].sum())
    with open(os.path.join(out, "counts.txt"), "w") as fh:
        for k, v in counts.items():
            fh.write(f"{k}\t{v}\n")
    print(open(os.path.join(out, "counts.txt")).read(), end="")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "out", "run"))
