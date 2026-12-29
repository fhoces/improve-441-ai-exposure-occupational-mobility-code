# Code for the UK transitions between AI exposure groups (Cazzaniga, Pizzinelli, Rockall and Tavares, 2024)

Code written by the census project from the paper, never run on the survey. What it does, how it was checked and what it does not do:
see the report, [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

- `code/run_all.py`, `code/pipeline.py`: the groups of ISCO-08 codes, the link of each person to the next quarter, the switches and the shares.
- `code/settings.json`: every open choice; `out/choices.tsv`: each with its place in the paper.
- `test/make_fake.py`, `test/test_all.py`, `test/planted.py`: made-up files laid out like the survey, the tests and the planted errors.
- `out/`: the results of the tests and one run on made-up files (`run_madeup/`, not a result of the paper).
- `log/frozen.txt`: the note written before the code.
- `inputs/SOURCES.tsv`: where each input can be found. No input is included.
