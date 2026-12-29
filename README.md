# Improvement of "Exposure to Artificial Intelligence and Occupational Mobility: A Cross-Country Analysis" (Cazzaniga, Pizzinelli, Rockall and Tavares)

IMF Working Paper WP/24/116, June 2024 (journal version: Economía LACEA Journal 24(1), 2025).

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, for the UK chain behind Figure 2 (the shares of occupation switchers who move between groups of exposure to AI, by
education), with tests on made-up files. It has never been run on the survey, so it gives no number of the paper. Everything is in `improved/`.
It holds none of the authors' materials and no input data.

## Where to get the original materials

- **The paper**: https://doi.org/10.5089/9798400278631.001. The authors published no code and no data for it. Section 2 of the report lists
  the places searched.
- **UK Labour Force Survey**, quarterly files 2010 to 2019 (or its longitudinal files): UK Data Service, End User Licence, after registration.
- **AI occupational exposure (AIOE)**, Felten, Raj and Seamans (2021), public by US occupation: https://github.com/AIOE-Data/AIOE. The
  ISCO-08 version the authors used is not published.
- **Potential complementarity index**, Pizzinelli and others (2023): not public as a file of scores by occupation.
- **A crosswalk from UK SOC 2010 to ISCO-08**: the paper does not say which one.

## Running

Python 3 with pandas and numpy. From `improved/`:

    python3 code/run_all.py <inputs folder>    # the survey files and the two score files, layout in the first lines of run_all.py
    python3 test/test_all.py                   # made-up files, a few seconds
    python3 test/planted.py                    # planted errors, each must make the tests fail

Every choice the paper leaves open is a setting in `improved/code/settings.json`, listed with its place in the paper in
`improved/out/choices.tsv`.
