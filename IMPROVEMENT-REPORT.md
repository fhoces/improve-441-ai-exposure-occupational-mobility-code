# Improvement report: code for the UK transitions between AI exposure groups

| | |
|---|---|
| Study | Exposure to Artificial Intelligence and Occupational Mobility: A Cross-Country Analysis |
| Authors | Mauro Cazzaniga, Carlo Pizzinelli, Emma Rockall and Marina M. Tavares, 2024 |
| Version used | IMF Working Paper WP/24/116, June 2024, https://doi.org/10.5089/9798400278631.001. The 2025 journal version (Economía LACEA Journal 24(1), https://doi.org/10.31389/eco.451) was read for the data section only |
| Census score before | 3 of 7: method described with no materials; the surveys are public, the authors published no code, data or result file |
| Census score after | 4 of 7: code for the UK chain now exists; it cannot run here, because the UK Labour Force Survey needs a registration and the complementarity index of the authors is not public; mark "our code, never run on the authors' data" |
| Date | 28 December 2026 |
| Done by | Opus 5.5 (search, code and tests; a second check by a new agent), under the census project's improvement protocol |
| Cost | 4.85 dollars at API list prices: 2.53 for the searches, the code and its checks and 2.32 for the second check and this repository |

## 1. Summary
The paper describes how it sorts occupations into three groups (low exposure to AI; high exposure with high complementarity; high exposure with low complementarity) and how it counts workers who switch occupation between two quarters, but the authors published no code and no data. This improvement adds Python code, written from the paper, for the UK panel of Figure 2: among college-educated workers who switch out of a highly exposed job with low complementarity, the share who move to a highly exposed job with high complementarity (about 0.34, read from the chart). **It has no result: it has never been run on the Labour Force Survey, and the made-up files it was tested on give no number of the paper.** The score moves from 3 to 4 because the code now exists, and for no other reason.

## 2. What the authors published
The paper and its journal version only. No code, no data, no table of scores by occupation, no data statement. Places searched: on 19 December 2026 the IMF pages of the paper, the journal page and its online annex, GitHub, Zenodo, OSF and Harvard Dataverse (nothing); on 28 December 2026 two GitHub searches and the DataCite index, which covers openICPSR, Harvard Dataverse, ICPSR and Zenodo (nothing).

## 3. What was improved
All code is in `code/`.
- `pipeline.py` does the five steps of the paper. It sorts ISCO-08 occupations into the three groups by the medians of the exposure index and the complementarity index across codes (page 7). It brings UK SOC 2010 codes to ISCO-08 codes. It reads one Labour Force Survey file per quarter, keeps workers aged 16 to 64 in employment, links each person to the next quarter, marks a switch when the ISCO-08 code changes, and computes the shares of Figure 2 by education and by the group of the earlier job.
- `run_all.py` runs it with one command and writes the shares of Figure 2 (UK panel), those of Figure 1 (no split by education), the group of each code, and the count of records kept at each step.
- `settings.json` holds every choice the paper leaves open (section 6).

The Brazilian half of the paper was not built. Its survey is public without registration, but the 32 quarterly files of 2012 to 2019 weigh about 7 GB, and the split by complementarity needs the authors' index, which is not public.

## 4. How it was checked
One agent wrote and ran everything, on made-up files only (`test/`). A second agent then checked it (end of this section).
- A small hand-made pair of quarters with every share known: 7 shares, the counts of pairs, switches and missing education, and the group of 8 codes, all equal.
- Twelve made-up quarters laid out like the survey (five waves per household, children and retired people, codes -8 and -9, the change of the education variable in 2015, occupation codes that change within one ISCO-08 code), drawn from transition shares set in advance: all 18 shares recovered within four standard errors.
- Six errors planted one at a time in a copy of the code: age filter dropped, pairs linked by household instead of person, shares taken over all workers instead of switchers, groups cut at the mean instead of the median, education taken after the switch, switches counted on UK codes instead of ISCO-08 codes. All six make the tests fail.
- The same run from a clean copy gives identical files.
Second check (28 December 2026), by a new agent that had not built it: its own code for the shares, written from the paper before reading ours, gives the same shares on the hand-made file and on two sets of twelve made-up quarters (main share 0.5000, 0.3429 and 0.3346 in both codes). Four more errors planted by the checker were caught: SOC codes assigned to the first rather than the lowest ISCO-08 code, quarters linked two apart, missing education counted as non-college, shares divided by the wrong total. A wrong weight would not be caught: the made-up weights are unrelated to anything else, and the build uses no weight.

## 5. What it does not do
It gives no number of the paper. It does not build the exposure and complementarity scores by ISCO-08 code: they must be supplied. It does not cover Brazil, the regressions (Tables 9 and 10), the life-cycle profiles or the wages. In the working paper, the table for the UK (Table 9) prints the same coefficients as the table for Brazil (Table 10).

## 6. Choices the paper does not state
Each is a setting in `code/settings.json`, listed with its place in the paper in `out/choices.tsv`. The ones that may matter most:
- Which identifier links a person across quarters (default: household serial and person number).
- How a UK SOC code that maps to several ISCO-08 codes is assigned (default: the lowest ISCO-08 code), and which crosswalk is used.
- What counts as college (default: degree or equivalent; "higher education" below degree counts as non-college, as in the journal's UK table).
- Weights (default: none; the paper names none for the UK).
- Quarters coded in SOC 2000 only (the paper's period starts in 2010): the code reads one occupation column for every quarter and maps it with a SOC 2010 crosswalk, so such quarters stop the run. They need a SOC 2000 crosswalk, or a later first quarter, which changes the sample.
- How the linked records are obtained. The paper says each person keeps one identifier over five quarters but not which files of the survey it used. The code reads one file per quarter, one row per person. The survey's longitudinal files (two and five quarters) hold a linked person on one row with their own weights; using them needs a step that reshapes them.
- The names of files and columns in the code (for example HSERIALP, PERSNO, ILODEFR, SOC10M, HIQUL15D) follow the survey's documented layout. No real file of the survey was opened, so they may need changing in `settings.json`.

## 7. How to get the data
- UK Labour Force Survey, quarterly files 2010 to 2019: UK Data Service, End User Licence, after registration. Not obtained.
- Exposure index (AIOE) of Felten, Raj and Seamans (2021): public at https://github.com/AIOE-Data/AIOE, by US occupation; the ISCO-08 version the authors used is not published. Not obtained.
- Complementarity index of Pizzinelli et al. (2023): not public. Not obtained.
- A crosswalk from UK SOC 2010 to ISCO-08: the paper does not say which. Not obtained.
The repository holds no data.

## 8. How to run it
Python 3.11 with pandas and numpy (run with Python 3.11.11, pandas 2.2.3, numpy 1.26.4).

From the folder `improved/`:

    python3 code/run_all.py <inputs folder> [<out folder>]   # needs the survey files and the two score files; layout in the first lines of run_all.py
    python3 test/test_all.py                                 # made-up files: 32 checks
    python3 test/planted.py                                  # six errors planted in a copy of the code; each must make the tests fail

## 9. Files
- The authors published no code or data, so there are no original materials to point to but the paper.
- `improved/` (the files of this work): `README.md`; `code/`, the code and `settings.json` with every open choice; `test/`, the generator of made-up files, the tests and the planted errors; `out/`, the choices with their place in the paper, the test results and one run on made-up files (`run_madeup/`, not a result of the paper); `log/frozen.txt`, the note written before the code; `inputs/SOURCES.tsv`, where each input can be found.
