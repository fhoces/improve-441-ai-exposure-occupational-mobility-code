"""Occupation switches across AI exposure groups, UK Labour Force Survey.

Code of the census project, written from the paper (Cazzaniga, Pizzinelli, Rockall and Tavares, IMF WP/24/116),
steps S1 to S5 of log/frozen.txt. Never run on the authors' data.
"""
import os
import re

import numpy as np
import pandas as pd

GROUPS = ["HEHC", "HELC", "LE"]


def classify_isco(scores, s):
    """S1. One row per ISCO-08 4-digit code, columns ISCO08, AIOE, THETA -> category LE, HELC or HEHC."""
    sc = scores.dropna(subset=["ISCO08", "AIOE", "THETA"]).copy()
    sc["ISCO08"] = sc["ISCO08"].astype(int)
    if sc["ISCO08"].duplicated().any():
        raise SystemExit("scores file: an ISCO-08 code appears twice")
    if s["median_over"] != "codes":
        raise SystemExit("median_over: only 'codes' is written (median across ISCO-08 codes, paper page 7)")
    med_e = sc["AIOE"].median()
    med_c = sc["THETA"].median()
    he = sc["AIOE"] > med_e
    hc = sc["THETA"] > med_c
    sc["CAT"] = np.where(~he, "LE", np.where(hc, "HEHC", "HELC"))
    return sc.set_index("ISCO08")["CAT"], (med_e, med_c)


def soc_to_isco(cw, s):
    """C4. UK SOC 2010 4-digit -> one ISCO-08 4-digit code."""
    cw = cw.dropna(subset=["SOC2010", "ISCO08"]).copy()
    cw["SOC2010"] = cw["SOC2010"].astype(int)
    cw["ISCO08"] = cw["ISCO08"].astype(int)
    if s["soc_to_isco"] == "lowest":
        return cw.groupby("SOC2010")["ISCO08"].min()
    if s["soc_to_isco"] == "first":
        return cw.groupby("SOC2010", sort=False)["ISCO08"].first()
    raise SystemExit("soc_to_isco must be 'lowest' or 'first'")


def quarter_of(name, s):
    m = re.search(s["lfs_file_regex"], name)
    if not m:
        return None
    season, yy = m.group(1), int(m.group(2))
    return 2000 + yy, s["season_to_quarter"][season]


def qindex(label):
    y, q = label.split("Q")
    return int(y) * 4 + int(q) - 1


def _num(x):
    v = pd.to_numeric(x, errors="coerce")
    return v.where(v >= 0)


def load_quarter(path, year, q, s):
    """S2 inputs: one person-quarter file -> standard columns."""
    head = pd.read_csv(path, sep="\t", nrows=0).columns
    edu = next((c for c in s["education_columns"] if c in head), None)
    need = s["person_id"] + [s["age_column"], s["employment_column"], s["occ_column"]]
    missing = [c for c in need if c not in head]
    if missing or edu is None:
        raise SystemExit(f"{os.path.basename(path)}: column(s) missing: {missing or ''} {'' if edu else 'education'}")
    cols = need + [edu] + ([s["weight_column"]] if s["weights"] != "none" else [])
    d = pd.read_csv(path, sep="\t", usecols=cols, dtype=str, keep_default_na=False)
    out = pd.DataFrame({
        "pid": d[s["person_id"]].apply(lambda r: "|".join(v.strip() for v in r), axis=1),
        "qi": year * 4 + q - 1,
        "age": _num(d[s["age_column"]]),
        "emp": _num(d[s["employment_column"]]).isin(s["employed_codes"]),
        "soc": _num(d[s["occ_column"]]),
    })
    e = _num(d[edu])
    out["college"] = np.where(e.isna(), np.nan, e.isin(s["college_codes"]).astype(float))
    out["w"] = _num(d[s["weight_column"]]) if s["weights"] != "none" else 1.0
    if out["pid"].duplicated().any():
        raise SystemExit(f"{os.path.basename(path)}: person id not unique within the quarter")
    return out


def load_lfs(folder, s):
    lo, hi = qindex(s["first_quarter"]), qindex(s["last_quarter"])
    parts = []
    for name in sorted(os.listdir(folder)):
        yq = quarter_of(name, s)
        if yq is None:
            continue
        qi = yq[0] * 4 + yq[1] - 1
        if lo <= qi <= hi:
            parts.append(load_quarter(os.path.join(folder, name), yq[0], yq[1], s))
    if not parts:
        raise SystemExit(f"no LFS quarter file in {folder} matches {s['lfs_file_regex']} between "
                         f"{s['first_quarter']} and {s['last_quarter']}")
    return pd.concat(parts, ignore_index=True)


def in_sample(df, s):
    """S2."""
    return df["emp"] & df["age"].between(s["age_min"], s["age_max"])


def build_pairs(df, soc_isco, cat, s, counts):
    """S3 and S4: adjacent quarters of the same person, both in sample, occupation coded in both."""
    df = df.copy()
    df["ok"] = in_sample(df, s)
    df["isco"] = df["soc"].map(soc_isco)
    counts["records"] = len(df)
    counts["records_in_sample"] = int(df["ok"].sum())
    counts["records_soc_not_in_crosswalk"] = int((df["ok"] & df["soc"].notna() & df["isco"].isna()).sum())
    df["cat"] = df["isco"].map(cat)
    counts["records_isco_without_score"] = int((df["ok"] & df["isco"].notna() & df["cat"].isna()).sum())
    a = df.rename(columns=lambda c: c + "_0" if c not in ("pid",) else c)
    b = df.copy()
    b["qi"] = b["qi"] - 1
    b = b.rename(columns=lambda c: c + "_1" if c not in ("pid", "qi") else c).rename(columns={"qi": "qi_0"})
    p = a.merge(b, on=["pid", "qi_0"], how="inner")
    counts["adjacent_pairs"] = len(p)
    keep = p["ok_0"] & p["ok_1"] if s["age_rule"] == "both" else (
        p["ok_0"] & p["emp_1"] & (p["age_1"] >= s["age_min"]))
    if s["age_rule"] not in ("both", "from"):
        raise SystemExit("age_rule must be 'both' or 'from'")
    p = p[keep & p["cat_0"].notna() & p["cat_1"].notna()].copy()
    counts["pairs_in_sample_with_category"] = len(p)
    p["switch"] = p["isco_0"] != p["isco_1"]
    counts["switches"] = int(p["switch"].sum())
    return p


def shares(p, s, counts):
    """S5. Among switchers by education and from-category, the share going to each category."""
    tag = "_0" if s["education_quarter"] == "from" else "_1"
    sw = p[p["switch"]].copy()
    sw["edu"] = sw["college" + tag]
    counts["switches_education_missing"] = int(sw["edu"].isna().sum())
    sw = sw[sw["edu"].notna()]
    sw["education"] = np.where(sw["edu"] == 1, "College", "No College")
    w = sw["w_0"]
    sw["w"] = w
    g = sw.groupby(["education", "cat_0", "cat_1"])["w"].agg(["sum", "size"]).reset_index()
    tot = g.groupby(["education", "cat_0"])["sum"].transform("sum")
    g["share"] = g["sum"] / tot
    full = pd.MultiIndex.from_product([["No College", "College"], GROUPS, GROUPS],
                                      names=["education", "cat_0", "cat_1"]).to_frame(index=False)
    g = full.merge(g, how="left", on=["education", "cat_0", "cat_1"])
    has = g.groupby(["education", "cat_0"])["size"].transform("sum") > 0
    g.loc[has, ["sum", "size", "share"]] = g.loc[has, ["sum", "size", "share"]].fillna(0)
    g["size"] = g["size"].astype("Int64")
    g = g.rename(columns={"cat_0": "from", "cat_1": "to", "size": "n_switches", "sum": "weight_sum"})
    return g[["education", "from", "to", "n_switches", "weight_sum", "share"]]
