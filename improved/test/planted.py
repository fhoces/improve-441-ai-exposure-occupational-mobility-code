"""Plant each error of log/frozen.txt in a copy of code/ and see that test/test_all.py fails. python3 test/planted.py"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.join(HERE, "..", "code")
M = {
    "P2 age filter dropped": [('df["emp"] & df["age"].between(s["age_min"], s["age_max"])', 'df["emp"] & True')],
    "P3 pairs linked on household only": [('df["ok"] = in_sample(df, s)\n',
                                           'df["ok"] = in_sample(df, s)\n    df["pid"] = df["pid"].str.split("|").str[0]\n')],
    "P4 shares over all workers of the from-group": [('sw = p[p["switch"]].copy()', 'sw = p.copy()')],
    "P5 cut at the mean, not the median": [('med_e = sc["AIOE"].median()', 'med_e = sc["AIOE"].mean()'),
                                           ('med_c = sc["THETA"].median()', 'med_c = sc["THETA"].mean()')],
    "P6 education taken at t": [('tag = "_0" if s["education_quarter"] == "from" else "_1"', 'tag = "_1"')],
    "P7 switch on SOC 2010, not ISCO-08": [('p["switch"] = p["isco_0"] != p["isco_1"]', 'p["switch"] = p["soc_0"] != p["soc_1"]')],
}
r0 = subprocess.run([sys.executable, os.path.join(HERE, "test_all.py"), CODE], capture_output=True, text=True)
if r0.returncode != 0:
    sys.exit("the unchanged code fails its own tests: planted errors cannot be judged")
print("unchanged code: all tests pass")
allok = True
for name, subs in M.items():
    d = tempfile.mkdtemp()
    shutil.copytree(CODE, os.path.join(d, "code"))
    f = os.path.join(d, "code", "pipeline.py")
    t = open(f).read()
    for a, b in subs:
        assert a in t, (name, a)
        t = t.replace(a, b)
    open(f, "w").write(t)
    r = subprocess.run([sys.executable, os.path.join(HERE, "test_all.py"), os.path.join(d, "code")], capture_output=True, text=True)
    failed = [l.split("\t")[1] for l in r.stdout.splitlines() if l.startswith("FAILED")]
    big = sum(x.startswith("T2") for x in failed)
    caught = r.returncode != 0
    allok &= caught
    print(f"{'caught' if caught else 'NOT CAUGHT'}\t{name}\t{len(failed)} checks failed ({big} on the large file): {'; '.join(failed[:2])}")
print("all planted errors caught" if allok else "SOME PLANTED ERROR NOT CAUGHT")
sys.exit(0 if allok else 1)
