# Testing

```
pip install -e ".[dev]"   # from the source folder; or: pip install "miras[all]" pytest
pytest -q                 # fast suite, ~40 s: 170 passed, 1 skipped (0.2.4)
pytest -q --run-slow      # also fits Stan models (needs CmdStan, ~2.5 min)
```

With only the core install (numpy), the suite still runs: tests that need
matplotlib, pandas, daftar or CmdStan skip themselves. (In 0.1.0 two tests
failed instead, because `miras.paper` imported matplotlib at module level;
fixed in 0.1.1 and pinned by `test_paper_modules_import_without_matplotlib`.)

The tests fall into three groups, and the first two are the ones that matter.

**The engine against theory** (`tests/test_theory.py`). Every prediction
comes from `miras.theory`, which is derived independently of the simulation
code: the neutral island model's F_ST (from an identity-by-state recursion),
neutral homozygosity, Ewens variant counts, and the replicator dynamics that
payoff-biased imitation follows in a large population (including the
Hawk-Dove mixed equilibrium and fixation in a coordination game). Agreement
here is evidence that the engine implements the model it claims to.

**The detectors against ground truth** (`tests/test_identify.py`). Toy
simulators (`tests/toys.py`) whose identifiability is known by construction:
a product, a sum or a ratio of two parameters (equifinal), an irrelevant
parameter (not identified), and several identified cases including a weakly
identified one and a strongly correlated one. Both directions are tested:

- **sensitivity**: each equifinal or uninformative toy must raise its finding;
- **specificity**: identified toys must stay quiet, because a detector that
  fires on everything is worse than no detector.

The thresholds in `miras.identify.Thresholds` are pinned by these tests.
Change one and the suite tells you which boundary moved.

**The convergence check against known failures** (`tests/test_v011.py`).
The same both-directions logic as the detectors, for Stan fits: a synthetic
copy of the stuck chain from the 0.1.0 end-to-end check (one chain diverging
on all 1,500 iterations at log θ = −1.2) must be named as the suspect chain; a
chain far from the others without divergences must be named too; a fit that
struggles everywhere must be reported without blaming one chain; a single
divergence must fail the fit; and a healthy fit must pass.

**Resuming is exact** (`test_abm_sweep_resumes_to_identical_results`). A
sweep resumed from a half-finished checkpoint must equal the uninterrupted
sweep bit for bit. The same was checked by hand with a real Ctrl-C (SIGINT)
halfway through a 462-simulation sweep.

**`miras.commons` against known results** (`tests/test_commons.py`). The
nine verification checks of the model specification (V1 to V9): resource
bookkeeping and the exact step of the first shortage, the sustainability
threshold ρ ≥ 1 − δ, water-filling allocation, the replicator decline under
plenty, the shortage-equals-cost equilibrium under rationing, conformity
fixation, symmetry between identical groups, containment by full
parochialism, and exact reproduction and resumption. Also: the no-innovation
reference has no adopters, and ownership bias slows introduction into a
parochial seed group.

**`miras.commons` tools from 0.2.1** (`tests/test_commons_v021.py`):
one-attribute backgrounds change only the named attribute and reject unknown
names or levels; condition filters give exactly the expected cells; summaries
written by 0.2.0 still build and analyse; `adoption_gap` equals mean adoption
minus A*; every kind of scenario-file mistake (missing file, invalid JSON, empty
or duplicate groups, unknown fields in any section, unknown timings) gives a
one-line message and exit status 2, never a traceback; the example scenario is
valid; and `miras commons analyze` produces every section, for one file and
for a comparison of several. The analysis was also checked by hand against
the 0.2.0 runs: its tables reproduce the numbers computed directly from the
summaries.

**`miras.commons` tools from 0.2.2** (`tests/test_commons_v022.py`): the
adoption in each group adds up, weighted by group size, to the overall
adoption; adding those columns leaves every other outcome of the same run
unchanged (same seed, same numbers as 0.2.1); the scenario report and CSVs
carry them; `--set` parses and type-checks values, reaches the model, leaves
results unchanged when set to the default and changes them otherwise, and
refuses `resource.rho` in E1; `--no-support` reaches the seeding; output names
carry `-off-`, `-nosupport`, `-set-`, `-steps` and `-seed` only when they
differ from the defaults; and `analyze` keeps same-named files from different
folders apart and reports a run compared with itself as identical cell by
cell. By hand: the four scenario runs of October 2026 were rerun with 0.2.2
and every column they share with the 0.2.1 outputs is identical.

**`miras.commons` from 0.2.3** (`tests/test_commons_v023.py`): each group's
shortfall, weighted by its demand, adds up to the overall shortage; with
power-weighted shares the powerful group is short less; the new outcomes
(`low_shortage`, `adoption_drift`, `settled`) leave every 0.2.2 outcome of the
same run unchanged; a run with nothing to change is settled and a run whose
adoption is still rising is not; scenario reports and `analyze` show how runs
end. For identifiability: the simulator's columns match each design, it is
reproducible from a seed, survey answers are counts out of the respondents,
water records show the power weighting, one reference table serves every
design, water records recover the power weighting better than a survey alone,
and `miras commons identify` writes its report and table, reuses the table, and
explains bad arguments in one line.

**`miras.commons` from 0.2.4** (`tests/test_commons_v024.py`): learning-event
counts (`LearningEvents`) obey every accounting identity (`social_switches ==
conf_switches + payoff_switches`, `adopt_ingroup <= adopt_social`,
`switch_to_majority <= switch_maj_eligible`), turn off conformist counts when
`tight_conformity` is off, and draw no random numbers (preserving 0.2.3
results bit for bit); `network`, `panel+network` and `panel+water+network`
select the expected columns on one shared table with finite rates in [0, 1];
`Mechanisms.with_enabled` and `--on` / `--target` reject unknown names or
`--on`/`--off` overlaps and tag output names cleanly; and variants D4c
(`ownership_rejection`), D3b (`within_group_status` + `--target`), and D8
(`power_imposition`) move adoption in their expected directions while leaving
default runs unchanged.

**`miras.paper` from 0.2.4** (`tests/test_paper_v024.py`): `init_radius_study`
fits and resumes cached `(radius, seed)` pairs and writes Markdown/JSON
summaries; `identify_stan` caches per-dataset fits, skips completed datasets
when extending `n_test`, and refits under `fresh=True`;
`longitudinal.posterior_simulations` and `abc.predict` resume from
half-finished checkpoints bit for bit; and `stan.convergence(...,
rhat_params=...)` judges `R-hat` on identified parameters while recording
`max_rhat_all`.

**Everything else**: engine invariants (group sizes conserved under
migration, models drawn from the learner's own group, exact conformity
probabilities, reproducibility from a seed), inference (ABC recovers an
analytic posterior, prior transforms round-trip), provenance (a daftar run
is recorded; missing daftar is a warning, not an error), and the paper
workflows (Stan input validity, packaged data, priors matching the Stan file).

## End-to-end checks before a release

The unit tests cannot cover the full-scale workflows, which take hours.
Before a release, run these on a real machine and compare with the expected
results. The reference values below come from the 0.1.0 check on an 8-core
Apple Silicon Mac (Python 3.11, CmdStan 2.40).

| # | Command | Expected | 0.1.0 result |
|---|---|---|---|
| 1 | `miras doctor` | every line `ok` | ok |
| 2 | `pytest -q` | 170 passed, 1 skipped (0.2.4); `pytest -q -m slow --run-slow`: 1 passed (2 min 19 s) | 76 passed, 1 skipped (0.1.0); 170 passed, 1 skipped (0.2.4) |
| 3 | the README's thirty-second example | `NOT_IDENTIFIED migration` in a region around 1.4 < θ < 2.2; θ contraction about 0.8 | contraction 0.82 / 0.39, region 1.46–2.2 |
| 4 | `miras paper dags` | causal effect near 2 (seed 1: 1.87) | 1.87, identical to Linux |
| 5 | `miras paper abm` | Fig. 3 pattern: conformity keeps F_ST high, migration lowers it, largest causal effect at θ = 1.4 | ok, 7.4 h |
| 6 | `miras paper longitudinal` (`--refit` in 0.2.4, default `--init-radius 0.5`) | converged on `(logit_mu, log_theta, age_effects)` (R-hat ≤ 1.01, 0 divergences), μ ≈ 0.1, θ ≈ 3 | 0.1.0 failed (1 stuck chain); **0.2.4 passed**: `max R-hat = 1.003`, 0 divergences, μ = 0.102, θ = 3.06 (1 h 45 min + 2 min posterior sims) |
| 7 | `miras paper longitudinal --identify` (quick 4→6 & medium 150×15, 9 datasets) | caches completed fits, runs `cores // 4` fits in parallel, leaves unconverged fits out unless `--keep-unconverged` | **0.2.4 verified**: quick 4→6 skipped 1–4 from cache (0 divs); medium 9-dataset run cached all 9 fits (2/9 converged at 1,200 iter, contraction μ = 1.00, θ = 0.99; θ = 3 needs more warmup/data) |
| 8 | `miras paper abc` (`--quick` smoke test in 0.2.4) | unbiased case: most mass on θ = 1, m = 0.3; contrast panels say `around m = ...`; prediction/contrast checkpointing | 0.1.0/0.1.1 full ok (17.6 h); 0.2.4 `--quick` ok (~15 s) |
| 9 | interrupt `miras paper abm` with Ctrl-C, then rerun the same command | `Interrupted after k/46200`, exit status 130, then `resuming: k/46200 simulations already done` | ok (0.1.1) |
| 10 | `miras paper longitudinal --init-study 5 --init-radii default,0.5` | compare convergence and stuck-chain rates across seeds | **0.2.4**: `default` 4/5 converged (1/20 stuck chains: seed 1); `r0.5` **5/5 converged** (0/20 stuck chains, `rhat(id)` 1.003–1.005) |

Notes for reading the output:

- Stan prints `normal_lpdf: Scale parameter is 0` and similar messages early in
  warm-up. These are harmless on their own; the convergence line printed after
  each fit is what counts.
- For check 6, a divergence count equal to a multiple of the post-warm-up draws
  per chain (1,500 by default) points to whole chains being stuck; 0.1.1 names
  them. Refit with `--refit --seed 2` (and optionally `--init-radius 0.5`), and
  record in this table whether the refit converged: that is the evidence the
  roadmap needs before changing the default initialisation.
- The ABC workflow warns when fewer than 100 posterior rows exist for a
  contrast and resamples. In 0.1.0 this happened for the unbiased contrasts
  (12 rows at the hard-coded m = 0.2); from 0.1.1 contrasts start from the
  posterior's most common migration value, which usually has many rows.
- In 0.1.0, interrupting a long run with Ctrl-C printed a `KeyboardInterrupt`
  traceback from every worker. From 0.1.1 it prints one line saying where
  progress was saved.

## End-to-end checks for `miras.commons`

Run on an 8-core Apple Silicon Mac with miras 0.2.0 (C1 to C5) and 0.2.1
(C6, C8 to C13), September and October 2026; 0.2.0, 0.2.1 and 0.2.2 give
identical numbers for the same seed. The expected values are what those runs gave; the "sustained" shares are averages
over 50 runs per cell, so expect differences of a few percentage points on
another machine or seed, not changes of direction.

| # | Command | Time | Expected | 0.2.0 result |
|---|---|---|---|---|
| C1 | `miras commons pilot` | 2 min | no innovation: 0% sustained, shortage exactly 0.150 (ρ 0.85) and 0.300 (ρ 0.7); every group seeded at scarcity under ρ 0.7: 100% | as expected; closely matches the development pilot |
| C2 | `miras commons e1 --cores 8` | 1 h 45 min | ρ 0.85: 0% sustained from any single seed; ρ 0.7: about 25%, best profiles about 95%; tightness effect about −0.44 | as expected (see `docs/commons-results-e1.md`) |
| C3 | `miras commons e1 --background low` | 2 h 07 min | 0% sustained, but a smaller adoption gap than C2 | 0% sustained; adoption gap −0.27 vs −0.43 |
| C4 | `miras commons e1 --off tight_sanctions` | about 1 h 45 min | every-group seeding under ρ 0.7 falls from about 96% to about 9%; tightness effect survives (about −0.40) | as expected |
| C5 | `miras commons scenario groups.json` | under a minute | a report ranking seed groups; from 0.2.2 also the adoption in each group (only Valley adopts) | 0.2.0 failed with a traceback when the file was missing; 0.2.1 prints one line saying how to create it (`miras commons example > groups.json`) |
| C6 | `miras commons analyze commons_output/e1_summary.csv commons_output/e1b-low_summary.csv commons_output/e1-off-tight_sanctions_summary.csv` | seconds | the tables in `docs/commons-results-e1.md` for the first file | new in 0.2.1 |
| C7 | interrupt any `miras commons e1` with Ctrl-C, then rerun it | | `resuming: k/N runs already done`, identical results | checked in development (`test_v9_resumed_experiment_is_identical`) |
| C8 | the five severe-stress knockouts (`--rho 0.7 --off ...`), compared with `analyze` | about 1 h each (50 to 79 min) | effect on sustained share (high − low), originate: tightness −0.06 without `tight_conformity`, −0.41 without `tight_caution`; power +0.06 without `power_share`, +0.28 without `power_prestige`; parochialism on introduction −0.04 without `ownership_bias` | as expected (0.2.1; `docs/commons-results-knockouts.md`) |
| C9 | the one-attribute backgrounds (`--rho 0.7 --background ...`) | about 1 h each | single-seed sustained share: tightness=low 41%, tightness=high 0% (every group seeded also 0%), wealth=low 4%, altruism=low 0%, power=high 15% | as expected (0.2.1; `docs/commons-results-backgrounds.md`) |
| C10 | `miras commons e1 --background tightness=low` (all conditions) | about 1 h 45 min | under mild stress single seeds sometimes succeed (12 to 17%), unlike the mid background (0%) | as expected (0.2.1) |
| C11 | the cross-checks: `--rho 0.7 --background power=high --off power_share` and `--rho 0.7 --background tightness=high --off tight_conformity` | 71 and 63 min | single seeds with powerful neighbours 15% → 40%, seed power 0 / 0 / 46% → 34 / 41 / 46%; tight background 0% → 88% (every group), 44% / 57% (single seeds) | as expected (0.2.1; `docs/commons-results-crosschecks.md`) |
| C12 | the replications: `--rho 0.7 --seed 2` and `--seed 3` (0.2.2 names them `e1-rho0.7-seed2_*`), compared with `analyze` | 79 and 64 min | references 0% / 96% / 25% / 25% and adoption gap −0.43 as with seed 1; every effect within 0.01; cell-by-cell mean absolute difference ≈ the sampling expectation (0.020) | as expected (0.2.1; `docs/commons-results-replication.md`) |
| C13 | `miras commons scenario examples/extremes.json`, plain and with `--off power_share` and `--off tight_conformity` | under a minute each | 0% sustained everywhere, except without conformity: Closed seeded or every group seeded at scarcity 100%, Closed introduced during plenty 86% | as expected (0.2.1; `docs/commons-results-scenarios.md`) |
| C14 | calibration sensitivity: `--rho 0.7 --reps 25 --set learning.beta_s=5` (and `beta_s=20`, `theta=1.2`, `theta=2`, `lambda0=2`, `lambda0=8`) | 33 to 36 min each | single-seed sustained (originate / introduce): β_s 5: 19 / 19%; β_s 20: 27 / 27%; θ 1.2: 37 / 40%; θ 2: 8 / 9%; λ₀ 2: 8 / 8%; λ₀ 8: 38 / 37%; tightness effect negative in all | as expected (0.2.2; `docs/commons-results-sensitivity.md`) |
| C15 | `--rho 0.7 --background tightness=high --off tight_conformity --no-support` | 83 min | introduce falls from 57% to 44%, equal to originate; originate cells identical to the run with support (same seeds) | as expected (0.2.2; `docs/commons-results-open-questions.md`) |
| C16 | `miras commons scenario examples/extremes.json --off tight_conformity,outgroup_filter`; `--off tight_conformity --set resource.rho=0.65`, `=0.75`; `--off tight_conformity --steps 1500` | under a minute each (1,500 steps: about a minute) | no filter: 100% at scarcity for every seeding except Marginal's; ρ 0.75: 0% except Closed seeded (14% scarcity, 70% introduced in plenty); ρ 0.65: 0%; 1,500 steps: as at 500 except every group at scarcity 92% | as found (0.2.2) |
| C17 | `--rho 0.85 --reps 25 --set learning.theta=1.2` and `--set learning.lambda0=8` | about 35 min each | single seeds (originate / introduce): θ 1.2: 0 / 0%, every group 55%; λ₀ 8: 34 / 40%, every group 89% | as found (0.2.2; `docs/commons-results-followups.md`) |
| C18 | `--rho 0.7 --reps 25 --set learning.theta=2 --off power_share` and `--off tight_conformity` | about 35 min each | equal shares: single seeds 12 / 13% (8 / 9% without the knockout); no conformity: 37 / 49%, the same as without conformity at θ = 1.5 | as found (0.2.2) |
| C19 | `miras commons scenario examples/extremes.json --off tight_conformity --set resource.rho=0.75 --steps 3000` | a few minutes | Closed seeded at scarcity 60 to 64% (14% at 500 steps); Closed introduced during plenty 30% (70% at 500 steps); everything else as at 500 steps | as found (0.2.2) |
| C20 | `miras commons e1 --rho 0.7 --reps 25 --steps 2000` | about four times a 500-step run | single seeds 26 / 31% (originate / introduce), every group 98%; tightness effect −0.26 / −0.27 (−0.44 / −0.46 at 500 steps); seed power low / mid / high 0 / 41 / 36% | as found (0.2.2; `docs/commons-results-followups.md`, part d) |
| C21 | `--rho 0.85 --reps 25 --set learning.lambda0=8` with `--off power_share` and with `--off tight_conformity` | about 35 min each | equal shares: power effect 0.00 (42 / 43 / 43%), single seeds 43 / 50%; no conformity: tightness effect −0.17 / −0.12, single seeds 38 / 50% | as found (0.2.2; part e) |
| C22 | `miras commons identify --seed-group Valley`, `--seed-group Highland`, `--mode all` (0.2.3) | about 13 min each on 2 cores, about 5 on 8 | contraction of the water-share weighting with survey + water records 0.87 to 0.97; of conformity with one survey 0.23 to 0.38, with waves + records 0.49 to 0.62; coverage 0.86 to 0.97 | as found (0.2.3; `docs/commons-identifiability.md`) |
| C23 | `miras commons identify --seed-group Valley --respondents 400` and `--waves 10` | a few minutes each on 8 cores | θ contraction, panel + records: 0.52 (400 respondents), 0.58 (10 waves), against 0.51; coverage 0.84 to 0.95 | as found (0.2.3; `docs/commons-identifiability.md`) |
| C24 | `miras commons identify examples/extremes.json --mode all` | a few minutes on 8 cores | θ contraction 0.13 (survey) to 0.35 (panel + records); γ 0.79 to 0.97 | as found (0.2.3) |
| C25 | `miras commons e1 --rho 0.7 --reps 25` with 0.2.3, then `analyze` | 25 min on 8 cores | references 0% / 98% / 25% / 25%; "How runs end": every group 98% sustained, 94% settled; single seeds 25% sustained, 27% low shortage, 66% settled | as found (0.2.3; `docs/commons-results-followups.md`, part f) |
| C26 | `miras commons identify` with 0.2.4 network designs: `examples/extremes.json --mode all` (5 and 10 waves), `--seed-group Valley` (5 and 10 waves), `--seed-group Highland`, `--mode all` | ~5–6 min each on 8 cores | 5-wave `panel+water+network` θ contraction 0.74 (extremes), 0.73–0.84 (example), γ 0.97–0.98, coverage 0.81–0.97; 10-wave network panels drop ABC coverage to 0.71–0.80 | as found (0.2.4; `docs/commons-identifiability.md`, `docs/commons-results-v024.md`) |
| C27 | `miras commons scenario examples/commons_scenario.json` and `examples/extremes.json` (default 2,000 steps vs `--steps 500`) | 75 s and ~1 min (27 s at 500) on 8 cores | 96–100% settled at 2,000 steps (vs 12–58% at 500 steps on `extremes.json`); Marginal adoption rises as runs settle | as found (0.2.4; `docs/commons-results-v024.md`) |
| C28 | `miras commons e1 --rho 0.7 --reps 25 --on ownership_rejection`, then `analyze` against `e1-rho0.7_summary.csv` (D4c) | 27 min on 8 cores | single seeds 25% → 0% (best profile 100% → 0%, adoption gap −0.43 → −0.69, 99% settled); every group stays 98% | as found (0.2.4; `docs/commons-results-v024.md`) |
| C29 | `miras commons scenario examples/commons_scenario.json --on within_group_status --target elite` and `--target peripheral` (D3b) | ~1 min each on 8 cores | elite beats peripheral when seeding Highland (scarcity Valley adoption 0.99 vs 0.81/0.71; plenty Highland originate 2% sustained) | as found (0.2.4; `docs/commons-results-v024.md`) |
| C30 | `miras commons scenario examples/commons_scenario.json` and `examples/extremes.json` with `--on power_imposition` (D8) | ~1 min each on 8 cores | Riverside rises from 0.03 to 0.73–0.92 (shortage 0.20 → 0.11–0.14); powerful holdouts (Highland, Dominant) stay near 0 | as found (0.2.4; `docs/commons-results-v024.md`) |

Notes for reading the output:

- The binary `sustained` outcome can be 0% while a lot is happening; read it
  together with `adoption_gap` (0.2.1) and the adoption columns, including the
  adoption in each group of a scenario (0.2.2).
- Individual cells are estimates from 50 runs (a 95% interval of up to ±14
  points); the replication (C12) found single cells differing by up to 36
  points between seeds, as sampling predicts. Compare averages over many
  cells, which agree to within 0.01.
- A knockout run is compared with the matching E1 run by `analyze`; with
  `--rho 0.7`, compare against E1 restricted the same way (`analyze ... --rho 0.7`).
