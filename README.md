# CLEWISE LAC models

OSeMOSYS models of six countries of Latin America and the Caribbean (Costa Rica, the Dominican Republic, Ecuador,
Guatemala, Honduras and Jamaica): one energy model per country, a road transport model for Jamaica and 18 sector
models (agriculture and land use, industrial processes, waste), 17 compiled by their A2 compilers and B1 runners and
the Guatemala land use model run by its own scripts. One command compiles every model, runs the scenario stages,
solves every scenario and writes the tables the papers analyse into `results/`.

## Layout

```text
run.py              the one command
lac_tables.py       the table reader every stage script, A2 compiler and B1 runner imports; stays at the root,
                    because every B1 runner finds the root by this file
clewise/            the Python package: pipeline/ (stage scripts, scenario rules, normal hydrology, renewable
                    targets, solve), results/ (the result table writers), gates/ (the check suite), workbooks/ (safe
                    save and cost repair of the A-O workbooks)
config/             configuration tables, among them config/execution/paths.csv (the folders below)
inputs/             model inputs read by the stages, with inputs/stage2_corrections/
areas/<Country>/    the six country folders with their model folders
results/            the paper tables of the last full run, results/stages/ (the Stage 0 to 3 outputs),
                    results/checks/<point>/ (the check summaries of each point), results/run_record.csv
docs/               the workflow and protocol documents and the file map
tests/              every test file, and tests/solve/
tools/              scripts the command does not run, with their old outputs under tools/legacy/
workspace/          generated files of a run outside the model folders (logs, timings, caches); ignored by Git
_LAC_HUB/           the job records
```

## The command

```text
py -I run.py                         every step, from the compile to the result tables and the checks
py -I run.py --steps                 the steps in order
py -I run.py --from <step> --to <step>
py -I run.py --reference <solved clone> --reference-results <folder of reference tables>
py -I run.py check --point <b1|final|results> [...]
```

The Python interpreter of the pipeline (with pandas and openpyxl), glpsol and CPLEX are found on PATH or in the
untracked file `config/execution/machine.local.json`; `config/execution/machine.example.json` lists its keys. The
solver of every solve is the one of `config/execution/solver.csv`. A solve counts only when that solve wrote its
output and the status is OPTIMAL (`clewise/pipeline/solve.py` and the glpsol wrapper delete an earlier output before
the solver starts); any other solve of Stage 0, Stage 3, Stage 4, a B1 runner or a model script stops the run with
the model, the scenario and the status. The compilers and runners sort every list they build from a set, so the
compiled rows come in the order of their names and no Python hash seed is set. A model of kind `scripts` of
`config/gates/models.csv` runs the script steps of `config/execution/model_scripts.csv`. The published energy and
sector totals (`inputs/scenarios/published_energy_totals.csv`, `published_sector_totals.csv`) are each compared with
the model quantity of their kind: a level, a cut against BAU or a cumulative cut against BAU. The steps follow
[the pipeline workflow](docs/PIPELINE_WORKFLOW.md); every table the command writes into `results/` is listed in
`config/results/paper_tables.csv`.

## Tests

```text
py -I run.py test
```

It runs every test file of `tests/` and prints one count line per file.

## File map

The [file map](docs/file-map.md) describes each folder and key file and what reads it.
