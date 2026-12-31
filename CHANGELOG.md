# Changelog

## 0.2.4 — 2026-12-31

Completes the 0.2.4 `miras.commons` roadmap (learning-event recording, network
identifiability designs, 2,000-step default horizon for scenarios, and
specification variants D4c, D3b and D8) and the `miras.paper` robustness items
(5-seed stuck-chain initialisation study, default `--init-radius 0.5`,
identified-parameter convergence checking, resumable parallel `--identify`,
and checkpointed posterior simulations and ABC predictions). Gives the exact
same numbers as 0.2.3 for the same seed whenever optional variants are left
off (pinned by bit-for-bit RNG checks and `tests/test_commons_v024.py`).

**`miras.commons`: learning events and network identifiability**
- `CommonsResult.events` (`LearningEvents`): per-step, per-group counts of
  conformist, payoff-based and experimentation events, social switches,
  in-group social adoptions, and switches toward the group majority. Count-only
  (uses no random draws; bit-for-bit identical to 0.2.3 for the same seed).
- `miras commons identify`: new designs `network`, `panel+network` and
  `panel+water+network` observing each group's share of social adopters naming
  an in-group source and share of social switchers moving toward their group's
  majority across each inter-wave interval. All seven designs share one
  reference table. On `examples/extremes.json` (5 waves), conformity
  contraction rises from 0.35 (`panel+water`) to 0.74 (`panel+network` /
  `panel+water+network`); on the example scenario it rises from 0.49–0.62 to
  0.72–0.84.

**`miras.commons`: scenario default horizon and specification variants**
- `miras commons scenario` now defaults to `--steps 2000` (tagged `-steps2000`
  in output names; E1 and `identify` remain 500 by default). On
  `examples/extremes.json`, settled runs rise from 12–58% at 500 steps to
  96–100% at 2,000 steps in about a minute on 8 cores.
- `--on` CLI flag and `Mechanisms.with_enabled(...)` expose optional variants:
  - D4c: `ownership_rejection` (already in the model, now selectable via CLI).
  - D3b: `within_group_status` + `--target {random,elite,peripheral}` with
    log-normal within-group status (`learning.status_sigma`, `beta_status`)
    and status-weighted role-model selection in `GroupedPopulation.random_members`.
  - D8: `power_imposition` (`learning.imposition_rate`, `imposition_threshold`)
    allowing powerful adopting groups to impose the innovation on weaker ones.

**`miras.paper`: longitudinal convergence and long-run robustness**
- `miras paper longitudinal --init-study N [--init-radii default,0.5]`: refits
  the same dataset across seeds and init radii, caching each fit and writing a
  Markdown/JSON summary of convergence and stuck-chain rates; companion script
  `scripts/check_rstan_stuck.R` runs the identical data and `.stan` model in
  R/`rstan`.
- Default `--init-radius` for `miras paper longitudinal` set to `0.5` after the
  5-seed init study (0/20 stuck chains and 5/5 converged vs 1/20 stuck chains
  and 4/5 converged with Stan's default 2.0), and the full-scale Fig. 4 refit
  now converges cleanly (`max R-hat = 1.003`, 0 divergences, recovering
  μ = 0.102 vs 0.1 and θ = 3.06 vs 3.0).
- `miras.inference.stan.convergence()` accepts `rhat_params` and records
  `max_rhat_all`. Longitudinal convergence judges `R-hat` on the identified
  parameters used for inference and Fig. 4 (`logit_mu`, `log_theta`,
  `age_effects`), avoiding false failures from the additive `logit_m` +
  `age_offsets` GP offset ridge while still reporting full-model `max_rhat_all`.
- Resumable, parallel `miras paper longitudinal --identify N`: caches each
  finished dataset (`identify_<k>/fit_cache.npz` + `fit_meta.json`), skips
  completed datasets on rerun (`--fresh` to refit), runs `cores // 4` datasets
  concurrently with bounded in-flight workers, and terminates workers cleanly
  on Ctrl-C.
- Checkpointing added to `longitudinal.posterior_simulations` and `abc.predict`
  (including ABC migration contrasts).

**Documentation and tests**
- `docs/commons-results-v024.md`: complete results summary for all 0.2.4
  `miras.commons` and `miras.paper` runs.
- `docs/commons-identifiability.md`: 0.2.3 follow-ups (400 respondents, 10
  waves, extreme groups) and 0.2.4 network designs across all six runs, plus
  the 10-wave ABC dimensionality caveat.
- `docs/commons-findings.md`: findings 32 to 39 (0.2.3 follow-ups and 0.2.4
  network identifiability, 2,000-step scenario convergence, and variants D4c,
  D3b and D8).
- `docs/commons-model.md`, `README.md`, `ROADMAP.md`, `TESTING.md`,
  `PUBLISHING.md`, and `CITATION.cff` updated.
- Tests: 12 new tests (`tests/test_commons_v024.py`, `tests/test_paper_v024.py`);
  170 passed, 1 skipped (fast suite), 1 passed (`-m slow --run-slow`).


## 0.2.3 — 2026-11-16

The identifiability step of the roadmap, and the two additions the October
runs asked for. Gives the same numbers as 0.2.2 for every outcome 0.2.2 had,
for the same seed and settings (checked on a scenario run and pinned by
`test_new_outcomes_change_no_old_number`).

**Identifiability: `miras commons identify`** (new module `miras.commons.identify`)
- `CommonsSimulator` turns a scenario into the data a field study would
  collect: surveys of adoption in each group (a binomial sample of
  `--respondents` people per group) at `--waves` times, and each group's
  water shortfall (delivery records) before each wave.
- Four designs from those columns: `survey` (one survey at the end),
  `survey+water`, `panel` (repeated surveys) and `panel+water`. One
  reference table serves every design, so comparing them costs no extra
  simulations.
- Parameters to recover: the conformity exponent θ, the power weighting of
  water shares γ, the value of saved water λ₀ and the payoff-learning slope
  β_s (`--params`; default θ, γ and λ₀). The report gives each parameter's
  contraction and 90% coverage per design, and the `miras.identify`
  findings (`NOT_IDENTIFIED`, `EQUIFINALITY`, with the region where they
  hold); the reference table is saved and can be reused (`--reuse`).
  Output names say the scenario, the start, the timing and any setting that
  differs from the defaults (e.g. `identify-example-introduce-Valley-scarcity`,
  `...-respondents400`, `...-waves10`).
- Default 12,000 simulations: with 3,000 the 30-column designs gave unstable
  contraction and coverage down to 0.72.

**New outcomes** (findings 22 and 26)
- Each group's water shortfall is recorded every step (`CommonsResult.shortfall`).
- `low_shortage`: the shortage over the last 100 steps is below 2%, whatever
  the adoption.
- `adoption_drift` and `settled`: the change in overall adoption between the
  last two 100-step windows, and whether it is below 0.02 (the noise between
  windows of a settled run is below 0.01). Unsettled runs are provisional.
- Scenario reports show both; `analyze` adds a table "How runs end".

**Documentation**
- `docs/commons-identifiability.md`: the first identifiability study.
- README, ROADMAP, TESTING, PUBLISHING and `docs/commons-model.md` updated.
- The documentation changes made after 0.2.2 was built (findings 19 to 28
  and their reports) are listed here for the record:

Documentation only (no code changes), from the second round of October runs
(calibration sensitivity with `--set`, `--no-support`, and three scenario
checks).

- `docs/commons-findings.md`: findings 19 to 22 (the conclusions survive the
  calibration; outside support explains why introduction can beat
  origination; the parochial filter keeps the closed group out; payoff
  learning alone settles just below the threshold, at every stress level
  tried), and corrections to findings 12, 17 and 18.
- New raw reports: `docs/commons-results-sensitivity.md` and
  `docs/commons-results-open-questions.md`.
- README, ROADMAP (what each step found against what was expected; next:
  real groups at three calibrations, short follow-ups, identifiability in
  0.2.3) and TESTING (checks C14 to C16).
- Third round (the optional follow-ups): findings 23 to 26 (mild stress is
  winnable when saved water is valued highly, not when conformity is
  weakened; θ acts only through conformity; with strong conformity equal
  water shares barely help; near the threshold 500 steps is not long
  enough), the raw report `docs/commons-results-followups.md`, TESTING
  checks C17 to C19, and a ROADMAP whose next steps are identifiability
  (0.2.3, with an outcome for small persistent shortages and a convergence
  check), two optional runs, and real groups when data become available.
- Fourth round (the two optional runs): findings 27 (a 2,000-step E1 keeps
  every conclusion but shrinks the tightness effect and favours middling
  over loose starting groups) and 28 (under mild stress, power acts through
  the water and tightness through conformity, as under severe stress);
  parts (d) and (e) of `docs/commons-results-followups.md`; TESTING checks
  C20 and C21; ROADMAP: no further runs needed with 0.2.2.


## 0.2.2 — 2026-10-13

From the October runs of `miras.commons` (cross-checks, replications with
seeds 2 and 3, and the extreme-group scenarios). Gives the same numbers as
0.2.1 for the same seed and settings; this was checked on all four scenario
runs.

**Experiments**
- Scenario outputs give the adoption in each group (mean of the last 100
  steps): `adoption_<group>` columns in the runs and summary CSVs, and a
  per-group table in the report. This is what explained every scenario
  result so far, and it replaces the helper script `examples/per_group.py`.
- `--set section.field=value` (repeatable) on `miras commons e1` and
  `scenario` changes any field of `learning`, `innovation` or `resource`,
  for calibration sensitivity (amendment A3) without editing code. Values
  are type-checked, unknown names are reported with the list of valid ones,
  and `resource.rho` in E1 points to `--rho`.
- `--no-support`: an introduced innovation comes without the subsidy and the
  outside demonstrators.
- Output names now say everything that differs from the defaults:
  `-off-...`, `-nosupport`, `-set-...`, `-steps<n>` and `-seed<k>`. In 0.2.1
  a second seed or a different number of steps overwrote the first run's
  files unless a separate `--outdir` was used. Runs with the default seed and
  steps keep their 0.2.1 names.

**Analysis**
- `analyze` keeps summaries with the same file name apart (prefixing the
  folder) instead of silently keeping only the last one.
- With several summaries, a cell-by-cell comparison: correlation, mean
  absolute difference of the sustained share and the difference sampling
  alone would produce. For replications it says whether two runs differ by
  more than Monte Carlo noise; for knockouts, how much a mechanism changes
  individual cells.

**Documentation**
- `docs/commons-findings.md`: eighteen findings from twenty-three full runs,
  with the numbers. New raw reports: `commons-results-e1.md` (the E1 report the
  README referred to as `commons-results-0.2.0.md`, which was missing),
  `-crosschecks.md`, `-replication.md`, `-scenarios.md`; the knockout and
  background reports regenerated in the same format, each with the command
  that reproduces it.
- The model specification moved to `docs/commons-specification.pdf`;
  `docs/commons-model.md` documents `--set`.
- README, ROADMAP, TESTING and PUBLISHING updated; the ROADMAP records what
  each planned step found against what was expected, and the next steps
  (calibration sensitivity with `--set`, three open questions, real groups,
  identifiability).
- Unreleased documentation changes after 0.2.1 (findings 1 to 10, the
  knockout and background reports, TESTING checks C8 to C10) are part of
  this release.

**Repository**
- Removed files that are generated or duplicated: `dist/` and
  `src/miras.egg-info/` (built fresh for each release), `groups.json`
  (identical to `miras commons example`), `examples/per_group.py` (now in the
  scenario report), and the `replication2.md` / `replication3.md` outputs
  (now `docs/commons-results-replication.md`). The seed-2 and seed-3 outputs
  moved from `commons_output_seed2/` and `commons_output_seed3/` to
  `commons_output/` under their 0.2.2 names. `.gitignore` now covers build
  output, tool caches and checkpoints.


## 0.2.1 — 2026-09-28

From the first full runs of `miras.commons` on a user's machine (pilot, E1,
E1b with a low background, E3 without sanctions, and a scenario).

**Experiments**
- One attribute at a time for the background groups (E1b):
  `--background tightness=low` or `--background tightness=low,power=high`;
  `low`, `mid` and `high` still set all five. The 0.2.0 E1b changed all five
  attributes at once, so it could not say which one mattered.
- Condition filters for `miras commons e1`: `--rho`, `--contact`, `--timing`.
  A knockout under severe stress only (`--rho 0.7 --off power_share`) takes
  half the time of a full E1. Output files are named after the filters.
- Two continuous outcomes in every run: `a_star` (the adoption share the
  commons needs) and `adoption_gap` (mean adoption over the last 100 steps
  minus `a_star`). The binary `sustained` hid that the low-background E1b
  spread the innovation widely but stalled just short of the threshold.

**Analysis**
- `miras commons analyze SUMMARY.csv [MORE ...]`: overview of sustained
  shares and adoption gaps; main effects of each seed attribute; where
  adoption happens by the seed group's power; tightness by power; introduce
  minus originate by parochialism; scarcity minus plenty; the best seed groups;
  and, for several files, effect sizes side by side on the sustained share and
  on mean adoption (backgrounds for E1b, knockouts for E3). Reads 0.2.0
  summaries too. Numpy only. `--out` writes the report to a file.
- `docs/commons-results-0.2.0.md`: that analysis applied to the 0.2.0 runs.

**Scenarios**
- A missing or malformed scenario file now gives one line saying what to
  change (missing file, invalid JSON, empty or duplicate groups, unknown
  fields in any section, unknown timings) instead of a traceback; exit status 2.
- `miras commons example > groups.json` prints an example scenario with three
  groups; the same file ships as `examples/commons_scenario.json`.

**Tests**: 20 new (`tests/test_commons_v021.py`); 130 passed, 1 skipped.


## 0.2.0 — 2026-09-27

**New: `miras.commons`**, a model of culturally different groups sharing a
common-pool resource, and of how to seed a resource-saving innovation so that
it spreads (the miras.commons model specification, with amendments A1 to A4).
- Groups differ in tightness (conformity, sanctions, caution), in-group
  altruism, out-group parochialism, wealth, political power and contact; the
  innovation originates in a group or is introduced from outside (ownership
  tags, subsidy, outside demonstrators), during plenty or at scarcity.
- Resource with recharge and storage, water-filling allocation under shortage
  (power-weighted between groups, equal quotas within), efficiency or
  sufficiency innovations.
- Experiments E1 (seed-group factorial), E1b (background levels), E2 (your own
  scenarios from JSON) and E3 (mechanism knockouts): `miras commons
  {pilot,e1,scenario}`, with CSV and Markdown outputs, exact checkpoint/resume
  and daftar tracking.
- Verification checks V1 to V9 against known results (`tests/test_commons.py`).

**Engine**
- `miras.engine.groups.GroupedPopulation`: groups of unequal size, and model
  choice across groups by contact, prestige and a parochial filter;
  `water_fill` for proportional allocation with caps. The equal-sized
  `Population` behind the paper models is unchanged.
- The long-run helpers moved to `miras.runner` (the old `miras.paper._runner`
  still works).


## 0.1.1 — 2026-09-26

Fixes from the first full-scale end-to-end check of 0.1.0 (macOS, 8 cores).

**Convergence**
- Every Stan fit (`miras paper dags`, `miras paper longitudinal`) is checked:
  converged means all R-hat ≤ 1.01 and no divergent transitions. Otherwise
  miras prints a per-chain table naming suspect chains (mostly divergent, or
  far from the other chains), marks the Fig. 4 PDF "Stan fit did NOT
  converge", and saves `convergence-seed-<seed>.json`. Caches loaded with
  `--reuse` are checked too. New: `miras.inference.stan.assess_chains`,
  `convergence`, `Convergence`.
- `--identify` leaves unconverged fits out of the report and lists them in its
  notes; `--keep-unconverged` keeps them. Reports show `info["notes"]`.
- `--init-radius R` (start chains in (−R, R) on the unconstrained scale) and
  `--refit` (reuse cached data, redo fit and posterior simulations).
- Each fit writes to its own `stan_output/seed-<seed>/` folder, so refits no
  longer mix CSV files from different fits (which made `cmdstanpy.from_csv`
  fail).

**Long runs**
- `miras paper abm` and `miras paper abc` checkpoint every two minutes and on
  Ctrl-C, and resume with results identical to an uninterrupted run
  (`--fresh` starts over).
- Progress lines estimate the time left.
- Ctrl-C prints one line and exits with status 130; worker processes no longer
  print tracebacks.

**ABC**
- Contrasts (panels c, f) are centred on the posterior's most common migration
  value instead of cells hard-coded from the paper's run; each panel states
  its centre. `--paper-contrasts` restores the original. Labels no longer
  cover the densities.

**Packaging and messages**
- matplotlib is imported lazily in `miras.paper`, so the core install can
  build Stan data and run the test suite (tests needing extras skip).
- When CmdStan is missing, the error says to run `install_cmdstan` and how to
  fix `SSL: CERTIFICATE_VERIFY_FAILED` on macOS.

**Documentation**
- README: installing CmdStan, measured run times, what the full-scale runs
  show, expected output of the thirty-second example, convergence of the
  longitudinal fit. TESTING: an end-to-end release checklist. PUBLISHING: the
  procedure as used, and why a PyPI page changes only with a new version.

## 0.1.0 — 2026-09-24

First release.

- **Engine.** Agent-based model of cultural transmission with pluggable
  structure (`Islands`), demography (`AgeStructured`, `WrightFisher`) and
  learning rules (`Neutral`, `Conformity`, `PayoffBias`, `Mixture`);
  infinite-alleles or finite variant sets; scalar or age-specific migration.
  Any nested parameter can be set by name (`model.set({"learning.theta": 2})`).
- **Theory.** `miras.theory` gives analytic predictions (island-model
  identity and F_ST, neutral homozygosity, Ewens variant counts, replicator
  dynamics) that the engine is tested against.
- **Inference.** Priors with working and unbounded scales; ABC with a reusable
  reference table and local-linear regression adjustment; ABC-SMC; Stan
  backend via CmdStanPy.
- **Identifiability report.** `identify()` and `analyze()` with two findings,
  `EQUIFINALITY` and `NOT_IDENTIFIED`, pinned by sensitivity and
  specificity tests on toy simulators with known answers.
- **The paper.** The three workflows of Deffner et al. (2024) as
  `miras paper {dags,abm,longitudinal,abc}`, plus a Stan identifiability
  mode for the longitudinal design (`--identify N`).
- **Provenance.** `track=True` / `--track` records runs with daftar; a no-op
  when daftar is not installed.
- **CLI.** `miras demo`, `miras doctor`, `miras paper`.
