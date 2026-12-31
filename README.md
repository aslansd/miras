# miras

**میراث** — *inheritance, heritage.* The same word in Persian, Turkish and
Azerbaijani (*miras*). Cultural inheritance is what this package models.

**Know whether your study can recover conformity and migration, before you
collect data.** And, new in 0.2.0, simulate how culturally different groups
sharing a common-pool resource take up a resource-saving innovation
(`miras.commons`).

miras simulates cultural evolution with agent-based models, and then asks the
question that decides whether a study is worth running: *given this design,
can the parameters of the process actually be recovered from the data?* It
simulates the study many times from known parameters, infers them back, and
reports what the design cannot distinguish.

```
pip install miras
```

Python 3.10+. Apache 2.0. One required dependency: numpy.

---

## Built on the Cultural Evolution Workflow

miras exists because of

> Deffner, D., Fedorova, N., Andrews, J. & McElreath, R. (2024). **Bridging
> theory and data: A computational workflow for cultural evolution.**
> *Proceedings of the National Academy of Sciences* 121(48), e2322887121.
> https://doi.org/10.1073/pnas.2322887121 ·
> [code](https://github.com/DominikDeffner/CulturalEvolutionWorkflow)

The paper argues for a workflow: build a generative model of the process,
simulate data from it, and check that your analysis recovers what you put in
*before* collecting real data. Its agent-based model, its three worked
examples, its Stan model and its migration data are all part of miras
(`miras paper ...`). What miras adds is the step the paper does by hand, once
per design, turned into a tool you can run on any design.

**If you use miras, please cite the paper.** The original code is CC0; see
`NOTICE` for the full attribution.

---

## The failure that matters

The paper contains its own motivating example. In its ABC analysis, cultural
F_ST is the only summary statistic. For a population simulated with unbiased
copying (θ = 1) and migration m = 0.3, the published run put 66% of the posterior mass on
θ = 0.5, m = 0.2. Weaker conformity plus less migration produces the same
between-group diversity as the truth.

That is **equifinality**: different processes, indistinguishable data. It is
the problem cultural evolution keeps rediscovering (neutral drift or weak
conformity from frequency data; conformity or migration from F_ST), and it is
invisible from inside a single analysis. The posterior looks like a posterior.
Nothing in the output says the design could never have told the two apart.

---

## The thirty-second version

```python
import miras
from miras import Model, Islands, WrightFisher, Conformity, CrossSectional, ModelSimulator, Uniform

model = Model(structure=Islands(n_groups=20, group_size=50), demography=WrightFisher(),
              learning=Conformity(), innovation=0.05, n_models=20)

study = ModelSimulator(model, summaries=["fst"], n_steps=150,
                       design=CrossSectional(n_per_group=30))      # 30 respondents per village

report = miras.identify(study, {"learning.theta": Uniform(0.5, 3.0),
                                "migration":      Uniform(0.0, 0.4)})
print(report.summary())
```

Run as-is (several minutes: 2,000 simulated studies on one core), this prints

```
parameter                contraction  90% coverage  bias (sd)
learning.theta                  0.82          0.86      +0.04
migration                       0.39          0.86      +0.01

[warning] NOT_IDENTIFIED migration (where 1.46 < learning.theta < 2.2)
```

Exact numbers vary slightly between machines; the finding does not.

On a 20-village population with a uniform prior on the conformity exponent
θ ∈ [0.5, 3] and the migration rate m ∈ [0, 0.4] (`examples/equifinality.py`,
2,000 simulated studies, 150 test datasets):

```
=== F_ST only (as in the paper) ===
parameter                contraction  90% coverage  bias (sd)
learning.theta                  0.80          0.89      +0.06
migration                       0.36          0.91      +0.09

[warning] NOT_IDENTIFIED migration (where 1.34 < learning.theta < 2.19)
    The posterior for migration is close to its prior (contraction 0.18 in this
    region): these summaries carry little information about it ...

=== F_ST + within-group diversity ===
learning.theta                  0.83          0.91      +0.03
migration                       0.60          0.91      +0.04

No findings.

=== F_ST + majority share + variants per group ===
learning.theta                  0.83          0.89      +0.03
migration                       0.41          0.90      +0.06

No findings.
Only partly constrained (contraction < 0.5): migration.
```

Three things this says that no single analysis would:

1. **F_ST recovers conformity well but migration badly, and only in part of
   parameter space.** Under moderate conformity, between-group differences are
   maintained by conformity whatever the migration rate, so F_ST says almost
   nothing about migration there. Averaged over the whole prior the problem is
   diluted (contraction 0.36); the regional check finds where it lives.
2. **The fix is a specific measurement, not "more data".** Adding within-group
   diversity, which a survey collects at no extra cost, removes the finding and
   raises migration's contraction from 0.36 to 0.60.
3. **Not every extra summary helps.** Majority share and the number of variants
   per group leave migration only partly constrained (0.41).

**Where the paper's trade-off appears.** I built this example expecting F_ST
alone to produce an `EQUIFINALITY` finding between θ and m, as in the paper's
motivating case. With 20 villages of 50 it does not: the posterior for a
conformist truth runs diagonally (more conformity plus more migration looks
alike), but too diffusely to count as a ridge. With smaller villages it does.
`miras demo` (10 villages of 40, 25 respondents each, 600 simulated studies):

```
=== F_ST only ===
learning.theta                  0.68          0.88      +0.06
migration                       0.48          0.85      +0.17
[warning] EQUIFINALITY learning.theta, migration (where learning.theta > 1.32)
    ... raising learning.theta can be offset by raising migration ...

=== F_ST + within-group diversity ===
learning.theta                  0.76          0.78      +0.11
migration                       0.65          0.75      +0.19
[warning] EQUIFINALITY learning.theta, migration (where learning.theta > 2.03)
```

Within-group diversity shrinks the equifinal region to strong conformity
but does not remove it. The demo is deliberately small, and its 90% intervals
cover the truth only 75–88% of the time; treat its numbers as indicative and
rerun with a larger `--n-reference` before relying on them.

The same question gave a different kind of answer for two population sizes.
That is the point of running the check rather than reasoning about it: which
failure a design has depends on the model, the prior and the design together.
The paper's own case used yet another model (age-structured, with a discrete
four-point prior on θ).

---

## Findings

| Finding | Question it answers |
|---|---|
| `EQUIFINALITY` | Do two parameters trade off against each other, so the data pin down a combination but not each one? Which direction is the trade-off? |
| `NOT_IDENTIFIED` | Is the posterior for this parameter just the prior coming back, with no information even jointly with others? |

Each finding is checked across the whole prior and within regions (thirds of
each parameter's range). A finding confined to a region carries a `where`,
e.g. `where 1.34 < learning.theta < 2.19`: problems that exist only in part of
parameter space are otherwise averaged away.

Alongside the findings, every report gives each parameter's **contraction**
(1 − posterior variance / prior variance: 0 means the data taught nothing,
1 means the parameter is pinned down), the **coverage** of 90% intervals
(should be near 0.90; far below means the inference itself is miscalibrated),
and the **bias**.

### How it decides

For each pseudo-observed dataset the posterior is examined on each prior's
working scale, standardised by the prior SD. A pair of parameters is
*equifinal* in that dataset when their joint posterior is a ridge: much
narrower in one direction than the other, well constrained across the ridge,
with the ridge running diagonally (it mixes both parameters), and with the
pair jointly learned clearly better than either parameter alone. The finding
is raised when that holds in at least 30% of test datasets.

Why not just flag a strong posterior correlation? Because two parameters can
be correlated *and* both well identified; flagging that would make the tool
fire on good designs. The test suite pins this case (`correlated identified`
must stay quiet).

### Why the naive version doesn't work

1. **Marginal posteriors hide equifinality.** Under a product confound each
   parameter's marginal posterior is only moderately narrow, which reads as
   "somewhat identified". The information is in the joint.
2. **Equifinality is not the same as no information.** A parameter in an
   equifinal pair can have low marginal contraction; reporting it as
   `NOT_IDENTIFIED` would send you looking for a missing summary rather than
   a missing *contrast*. miras reports one or the other, never both.
3. **A single test dataset is an anecdote.** Ridges bend: whether θ and m
   trade off can depend on where in parameter space the truth lies. miras
   evaluates many truths, reports how often the ridge appears, and where in
   parameter space.

---

## Comparing designs costs no extra simulations

Build one reference table with every summary you might measure, then evaluate
designs by selecting columns:

```python
table = miras.ReferenceTable.build(study_with_all_summaries, priors, 2000, cores=8)

for summaries in (["fst"], ["fst", "within_diversity"], ["fst", "majority_share", "n_variants"]):
    print(miras.identify(study, priors, table=table.select(summaries)).summary())
```

`examples/equifinality.py` does exactly this; `miras demo` is a smaller,
faster version (a few minutes on one core).

---

## The engine

| Component | Options |
|---|---|
| structure | `Islands(n_groups, group_size, size_grid, r_dist)`: villages on a grid; migrants choose destinations by distance; group sizes conserved |
| demography | `AgeStructured(r_mort, max_age, r_learn, ...)` as in the paper; `WrightFisher()` for non-overlapping generations |
| learning | `Neutral()`, `Conformity(theta)`, `PayoffBias(payoffs, strength)` for frequency-dependent games, `Mixture(rules, weights)` |
| migration | scalar, or age-specific (e.g. the Dutch rates in `miras.paper._data`) |
| variants | infinite alleles (every innovation is new) or a finite set |

```python
res = model.set({"learning.theta": 2.0, "migration": 0.1}).simulate(300, seed=1,
                                                                    record=["fst", "n_variants"])
res.series["fst"]
```

### Checked against things that do not depend on it

| Prediction (`miras.theory`) | Agreement |
|---|---|
| F_ST of the neutral island model, from an identity-by-state recursion | within 1% in three regimes (tested to 6%) |
| Homozygosity of a neutral Wright-Fisher population | within 1% (tested to 5%) |
| Number of variants, Ewens sampling formula | within 6% (diffusion approximation; tested to 10%) |
| Payoff-biased imitation vs. the replicator equation (Hawk-Dove) | max deviation 0.004 over 60 steps |
| Hawk-Dove mixed equilibrium p* = V/C | within 0.02 |
| Coordination game fixates on the side of its unstable point | yes, both sides |
| Conformity exponent orders within-group diversity | θ = 0.8 > 1 > 2 |

`PayoffBias` is the bridge to evolutionary game theory: in a large population
proportional imitation follows the replicator dynamics exactly in
expectation, which is what the test checks.

---

## Inference backends

| Backend | Use |
|---|---|
| `ReferenceTable` | Rejection ABC with local-linear regression adjustment (Beaumont et al. 2002). Amortised: one set of simulations serves every query. Default for `identify`. |
| `ABCSMC` | Sequential Monte Carlo ABC with adaptive tolerances (Beaumont et al. 2009). Sharper posteriors for a single dataset. `identify(..., method="smc")`. |
| Stan | Via CmdStanPy, for likelihood-based models such as the paper's longitudinal model. `analyze()` accepts posteriors from any backend. |

For a model outside miras, wrap any function: `miras.FunctionSimulator(fn)`
with `fn(params: dict, rng) -> summaries`.

---

## The paper's three workflows

```
miras paper dags             # synthetic data from a DAG, power analysis, causal effect
miras paper abm              # migration x conformity sweep, Fig. 3
miras paper longitudinal     # longitudinal Stan model and causal effects, Fig. 4
miras paper longitudinal --identify 9   # resumable + parallel Stan identifiability
miras paper longitudinal --init-study 5 # compare Stan init radii across seeds (0.2.4)
miras paper abc              # the paper's ABC analysis, Fig. 5
```

`--identify` uses Stan as the inference backend: it simulates longitudinal
datasets at known (μ, θ), fits the paper's model to each and hands the
posteriors to `miras.analyze`. With `--quick` the posteriors look sharp
(contraction 0.98–0.99 in the test suite's two datasets), but those tiny fits
do not pass the convergence check (R-hat about 1.45), so they show that the
pipeline runs, not that the design works. The full-size run is the real test.

Every workflow has `--quick` for a smoke test, `--cores`, `--seed`,
`--outdir` and `--track`. The Stan-based ones (`dags`, `longitudinal`) need
CmdStan; see [Installing CmdStan](#installing-cmdstan).

The full analyses are as heavy as the originals. Measured on an 8-core Apple
Silicon Mac (miras 0.1.0, Python 3.11, CmdStan 2.40):

| Command | Time | Output |
|---|---|---|
| `miras paper dags` | under a minute (plus ~5 s to compile the Stan model once) | `DAGstoData_Plots/` |
| `miras paper abm` | 7.4 h (46,200 simulations) | `output/Abstract_ABM.pdf`, `output/abm_results.npz` |
| `miras paper longitudinal` | about 1 h 45 min, almost all of it the Stan fit | `output/TimeSeries.pdf` |
| `miras paper longitudinal --identify 9` | roughly 2 h per dataset, so most of a day | `output/longitudinal_identifiability.md` |
| `miras paper abc` | 17.6 h (2 × 100,000 simulations) | `output/abc_result.png` |

Intermediate results are cached, so figures can be redrawn without rerunning:
`miras paper abm --plot-only`, `miras paper longitudinal --reuse`,
`miras paper abc --reuse`.

The long runs survive interruption. `miras paper abm`, `miras paper abc`
(including posterior predictions and migration contrasts from 0.2.4), and
`miras paper longitudinal`'s posterior simulations save a checkpoint every
two minutes and on Ctrl-C; `miras paper longitudinal --identify` caches each
completed dataset fit (`identify_<k>/fit_cache.npz`) and fits `cores // 4`
datasets in parallel. Running the same command again resumes where it stopped
(`--fresh` starts over). A resumed run gives exactly the same numbers as an
uninterrupted one, because every simulation's seed is fixed by its position
in the job list; this is tested. Progress lines show an estimate of the time
left.

### What the full-scale runs show

These are from the end-to-end check of 0.1.0 (the simulations are unchanged
in 0.1.1).

- **DAGs**: the estimated causal effect of M on D is 1.87 (90% interval about
  −0.6 to 4.3; true value 2). The same seed gives the same estimate on macOS and
  Linux.
- **ABM (Fig. 3)**: the qualitative result of the paper. Conformity maintains
  between-group differences, migration erodes them, and the causal effect of
  raising migration from 0.1 to 0.2 is largest under weak conformity (θ = 1.4).
- **ABC (Fig. 5)**: for the unbiased population (truth θ = 1, m = 0.3), 94% of
  the accepted simulations sit on the true cell; the paper's published run put
  66% on a wrong one. For the conformist population (truth θ = 2, m = 0.1) all
  1,000 accepted simulations sit on θ = 3, m = 0.2: more conformity plus more
  migration reproduces the observed F_ST. That is the trade-off `miras demo`
  flags as `EQUIFINALITY` for strong conformity. Two cautions: this is one
  reference dataset, and "100%" is an artefact of rejection on a discrete grid,
  not certainty (re-simulating from that cell gives F_ST centred at 0.587, below
  the reference 0.605).
- **Longitudinal (Fig. 4)**: in 0.1.0 one chain got stuck; with 0.2.4's
  `--init-radius 0.5` default and identified-parameter convergence check, the
  full-scale refit converges cleanly (`max R-hat = 1.003`, 0 divergences,
  posterior means μ = 0.102 vs 0.1 and θ = 3.06 vs 3.0; 1 h 45 min); see below.

**ABC contrasts (panels c and f).** The original code computes the effect of
±10 points of migration around fixed cells (m = 0.2 for the unbiased case,
m = 0.1 for the conformist case), which are where the paper's own posterior
landed. When a posterior lands elsewhere, as the conformist one did above,
those contrasts are taken around the wrong place. From 0.1.1 the contrasts
are centred on the posterior's most common migration value, and each panel
says which (`around m = ...`); a direction that would leave the prior range
is omitted. `--paper-contrasts` restores the original scheme.

### Convergence of the longitudinal fit

In the 0.1.0 end-to-end check the Stan fit reported `max R-hat = 1.619,
divergent transitions = 1500`. 1,500 is exactly the number of post-warm-up
draws in one chain: one of the four chains got stuck in a region with
θ ≈ 0.3 and diverged on every iteration, while the other three recovered the
truth (μ ≈ 0.10, θ ≈ 3). The pooled posterior mean (θ = 2.39) and panels b–d of
`TimeSeries.pdf` mixed in the stuck chain: a second mode in μ, a spike near
θ = 0.3 and a jagged age-migration band. miras 0.1.0 printed the numbers but
did not warn.

From 0.1.1 every Stan fit (in `dags` and `longitudinal`) is checked. A fit
counts as converged only with every R-hat ≤ 1.01 and no divergent
transitions. Otherwise miras prints a per-chain table that names the suspect
chains, for example

```
WARNING: the Stan fit did NOT converge; do not use its posterior as is.
  max R-hat = 1.620, divergent transitions = 1500  (need R-hat <= 1.01 and 0 divergences)
  chain  divergences     log_theta      logit_mu
      1            0         1.100        -2.200
      2            0         1.098        -2.198
      3         1500        -1.200        -2.410   <- suspect
      4            0         1.100        -2.201
  - chain 3 diverged on 1500 of 1500 iterations (it is stuck, not sampling)
```

The figure is still drawn, with "Stan fit did NOT converge" across the top,
and the diagnostics are saved to `output/convergence-seed-<seed>.json`. A
cached fit loaded with `--reuse` is checked too. With `--identify`, fits that
do not converge are left out of the report and listed in its notes
(`--keep-unconverged` keeps them).

**What the 0.2.4 initialisation study found (December 2026).** Refitting the
full-scale longitudinal dataset across five seeds (20 chains per radius) with
`miras paper longitudinal --init-study 5 --init-radii default,0.5` showed two
separate behaviours in `Longitudinal_Conf.stan`:

1. **Smaller initialisation stops stuck chains.** With Stan's default
   `init_radius = 2.0`, 1 of 5 fits (1/20 chains: seed 1, chain 1) got stuck
   with 1,500/1,500 divergences (`max R-hat = 1.600`); the other 4 seeds
   converged cleanly (`R-hat` 1.002–1.004, 0 divergences). With
   `--init-radius 0.5`, **5 of 5 fits converged** (0/20 stuck chains, 0
   divergences, `R-hat` 1.003–1.005 on the identified parameters). From 0.2.4,
   `--init-radius 0.5` is the default for `miras paper longitudinal` (pass
   `--init-radius 2.0` to reproduce Stan's default).
2. **An additive GP offset ridge affects `logit_m` and `age_offsets` only.**
   Because `age_effects = logit_m + age_offsets` with a high-correlation GP
   (`rho ~ beta(30, 1)`), shifting `logit_m` up and `age_offsets` down leaves
   `age_effects` and the likelihood nearly unchanged (`R-hat` 1.025–1.281 on
   `age_offsets`/`logit_m` even when `logit_mu`, `log_theta` and all 90
   `age_effects[*]` have `R-hat` ≤ 1.005). From 0.2.4, longitudinal
   convergence judges `R-hat` on `logit_mu`, `log_theta` and `age_effects`
   while still recording the full-model `max_rhat_all` in
   `convergence-seed-<seed>.json`.

Refitting after any failed run:

```
miras paper longitudinal --refit --seed 2                    # same data, new chain seeds (init-radius 0.5)
miras paper longitudinal --refit --seed 2 --init-radius 2.0  # use Stan's default init radius
```

`--refit` keeps the cached simulated data and redoes the Stan fit and the
posterior simulations. Each fit writes its CSV files to its own folder,
`output/stan_output/seed-<seed>/`, so refits never mix with earlier ones.
Whether the original R/`rstan` backend shows the same stuck-chain rate has
not been run directly (R/`rstan` was not installed on the test machine;
`scripts/check_rstan_stuck.R` is included to run the identical data and
`.stan` file in R/`rstan`).

These are ports of the original R code, and in porting it a few bugs were
fixed rather than reproduced. Each is marked with a `NOTE` comment:

1. **Power analysis**: the R loop fitted `data[[i]]` (the sweep index) instead
   of `data[[j]]` (the replicate), so all 200 replicates were one dataset.
2. **Longitudinal data**: the first recorded year's group was never filled in,
   so every participant's first analysed year was coded as a migration,
   inflating the estimated migration rates.
3. **Ageing**: in R, `Age[idx[-babies]]` selects nobody when a group has no
   deaths, so nobody in that group ages that year. `AgeStructured(legacy_aging=True)`
   (or `--legacy-aging`) reproduces the original.
4. Smaller: swapped axis labels on the power heat map, a one-year shift of the
   reference curve in Fig. 4c, undefined object names in the ABC plotting code,
   hard-coded plot annotations from one particular run.

The Stan model's array syntax was updated for Stan ≥ 2.33 (the original no
longer compiles); the model is unchanged.

---

## Common-pool resources: `miras.commons` (new in 0.2.0)

Several groups share one resource, such as water. An innovation cuts each
adopter's consumption at a cost: a device, or a convention of using less.
Groups differ in cultural tightness, in-group altruism, out-group
parochialism, wealth and political power. The question: **to get the
innovation widely adopted and the commons governed sustainably, which group
should it start in, should it originate there or be introduced from outside,
and when?**

```python
from miras.commons import CommonsModel, Group, Seeding

groups = [Group(name="A", tightness=0.9, power=2.0), Group(name="B", tightness=0.1),
          Group(name="C", parochialism=0.9)]
model = CommonsModel(groups)
result = model.run(500, Seeding(mode="introduce", group=1, timing="scarcity"), seed=1)
print(result.outcomes())   # adoption, sustained or collapsed, adoption gap, reach, inequality, ...
```

Each step the store recharges, water is harvested (rationed under shortage,
with a larger share for powerful groups), payoffs combine service, cost,
sanctions from the group's norm and in-group valuation of saved water, and
people learn from their own group or, via contact, prestige and a parochial
filter, from others. Every mechanism has a switch, so any result can be traced
to the mechanism behind it. The model, step by step, with every default, is in
`docs/commons-model.md`; the reasoning behind each design choice is in the
model specification (with amendments A1 to A4), `docs/commons-specification.pdf`.

### Commands

```
miras commons pilot                            # which regimes occur (a couple of minutes)
miras commons e1 --cores 8                     # E1: 3,904 cells x 50 runs (~1 h 45 min on 8 cores)
miras commons e1 --background tightness=low    # E1b: one background attribute changed
miras commons e1 --rho 0.7 --off power_share   # E3: a knockout, severe stress only (~1 h)
miras commons e1 --rho 0.7 --seed 2            # a replication: writes e1-rho0.7-seed2_* (0.2.2)
miras commons e1 --rho 0.7 --set learning.theta=2   # calibration sensitivity (0.2.2)
miras commons e1 --rho 0.7 --on ownership_rejection # specification variant D4c (0.2.4)
miras commons example > groups.json            # a scenario file to edit
miras commons scenario groups.json             # E2: your own groups (default 2,000 steps in 0.2.4)
miras commons scenario groups.json --on within_group_status --target elite  # D3b (0.2.4)
miras commons scenario groups.json --on power_imposition                    # D8 (0.2.4)
miras commons analyze commons_output/e1_summary.csv commons_output/e1-rho0.7-off-power_share_summary.csv
miras commons identify groups.json --seed-group Valley   # which field data can tell the mechanisms apart (0.2.3-0.2.4)
```

- `--background` takes `low`, `mid` or `high` (all five background attributes)
  or `attribute=level[,attribute=level]` to change only the named ones.
- `--rho`, `--contact` and `--timing` restrict E1 to some conditions; the
  output files are named after them (e.g. `e1-rho0.7-off-power_share_summary.csv`).
- `--off` switches default mechanisms off (`tight_conformity`,
  `tight_sanctions`, `tight_caution`, `ingroup_value`, `outgroup_filter`,
  `ownership_bias`, `wealth_cost`, `power_prestige`, `power_share`), and
  `--on` (0.2.4) switches optional specification variants on
  (`ownership_rejection` [D4c], `within_group_status` [D3b],
  `power_imposition` [D8]). `--target` (`random`, `elite`, `peripheral`)
  selects first adopters under D3b.
- `--set section.field=value` (0.2.2, repeatable) changes any field of
  `learning`, `innovation` or `resource` (listed with their defaults in
  `docs/commons-model.md`), e.g. `--set learning.beta_s=5 --set innovation.cost=0.2`.
- `--no-support` (0.2.2) introduces the innovation without the subsidy and
  the outside demonstrators that otherwise come with introduction.
- Output names say what was run (0.2.2–0.2.4): `-off-...`, `-on-...`,
  `-target-...`, `-nosupport`, `-set-...`, `-steps<n>` (when not 500) and
  `-seed<k>` (when not 1), so replications and variants can share one folder.
  `miras commons scenario` defaults to 2,000 steps from 0.2.4 (tagged
  `-steps2000`), while E1 and `identify` remain 500 steps by default.
- Every run writes one CSV row per run, a summary CSV (mean and 95% interval
  per cell) and a Markdown report; runs checkpoint and resume exactly.
  Scenario reports also give the adoption in each group (0.2.2), which is
  usually what explains a scenario's result.
- `analyze` turns one or more summaries into tables: references, main
  effects of each seed attribute, where adoption happens by power, tightness by
  power, introduce versus originate by parochialism, scarcity versus plenty,
  the best seed groups, and, for several files, effect sizes side by side and
  (0.2.2) a cell-by-cell comparison that says whether two runs differ by more
  than sampling noise.

- `identify` (0.2.3–0.2.4) asks which study designs could recover the
  conformity exponent θ, the power weighting of water shares γ and the value
  of saved water λ₀ from field data (see "Which field data can tell the
  mechanisms apart" below). It simulates 12,000 studies of the scenario
  (about 5 minutes on 8 cores for three groups), and compares seven designs
  from one shared reference table: `survey`, `survey+water`, `panel`,
  `panel+water`, plus (0.2.4) `network`, `panel+network` and
  `panel+water+network`. `--params`, `--respondents`, `--waves`, `--mode`,
  `--timing`, `--off`, `--on`, `--target` and `--set` change what is
  simulated; `--reuse` reuses the saved simulations.
- Runs end with `low_shortage` (shortage below 2%) and `settled` (adoption
  moved by less than 0.02 between the last two 100-step windows) from 0.2.3;
  an unsettled run's outcome is provisional.

A scenario file (`miras commons example` prints a fuller one):

```json
{"groups": [{"name": "A", "size": 300, "tightness": 0.9, "power": 2.0},
            {"name": "B", "size": 150, "tightness": 0.2, "parochialism": 0.8}],
 "resource": {"rho": 0.8},
 "timings": ["scarcity"]}
```

Attributes left out take their defaults (size 200, tightness, altruism and
parochialism 0.5, wealth and power 1, contact 0.1). A mistake in the file is
reported in one line saying what to change. `examples/extremes.json` is a
stress test with four groups at the extremes of the attributes.

### What the runs show (September–December 2026)

Sixty-three full runs on an 8-core Mac (miras 0.2.0 to 0.2.4, which give
identical numbers for the same seed and default settings): E1, six mechanism
knockouts, seven backgrounds, two knockouts inside backgrounds, two
replications with other seeds, four scenarios, six calibration-sensitivity
runs, five runs on open questions, eight follow-ups, twelve identifiability
studies (six in 0.2.3 and six with network designs in 0.2.4), an E1 rerun
with 0.2.3 outcomes, three horizon-check scenario runs, and five variant
runs (D4c, D3b and D8). The full list of thirty-nine findings, with the
numbers, is in **`docs/commons-findings.md`**; the tables behind them are in
`docs/commons-results-*.md` (including `docs/commons-results-v024.md`) and
can be regenerated with `miras commons analyze`. Numbers are conditional on the calibration
(amendment A3): read the comparisons, not the exact percentages. Severe stress
means ρ = 0.7, mild stress ρ = 0.85; "sustained" means adoption ends above the
share the commons needs.

1. **Under mild stress no single seed group sustains the commons** (0%). Only
   seeding every group does, and only as shortages begin (63%), not during
   plenty (4%).
2. **Tight groups are poor starting points, because of conformity**: 45% /
   30% / 1% by the seed group's tightness, levelled without conformity
   (38% / 42% / 32%), barely changed without caution or sanctions.
3. **Sanctions hold the finish**: every group seeded, 96% sustained; without
   sanctions, 9%.
4. **Power works through the water, not prestige**: 0% / 46% / 29% by the
   seed group's power, unchanged without prestige, 41% / 46% / 47% with equal
   shares in a shortage (single-seed success 25% → 45%).
5. **Parochialism matters only for outsiders' practices, through ownership**
   (−0.14 on introduction, 0.00 on origination; −0.04 without ownership).
6. **The neighbours matter more than the pioneer**: single-seed success with
   loose neighbours 41%, middling 25%, more powerful 15%, poorer 4%, less
   altruistic 0%, tight 0%. **Power is relative**: with more powerful
   neighbours only an equally powerful pioneer succeeds.
7. **The neighbour effects run through the same mechanisms** (cross-checks,
   October 2026). With equal water shares, a pioneer weaker than its
   neighbours succeeds again (15% → 40%; seed power 0/0/46% → 34/41/46%).
   Without conformity, tight neighbours stop blocking the practice (0% →
   88% with every group seeded, 44% / 57% for single seeds).
8. **The effects are not Monte Carlo noise** (replication with seeds 2 and 3):
   every headline number reproduces to within 0.01, and the cell-by-cell
   differences are exactly what sampling 50 runs per cell predicts.
9. **In scenarios, the groups that refuse decide the outcome.** In the example
   scenario only the loose, altruistic group adopts; the powerful tight one
   and the poor one do not, and nothing is sustained. With four extreme
   groups, the two tight groups never adopt and no starting point is enough;
   without conformity the commons is sustained only when the practice starts
   in the closed, parochial group (or in every group at once), because its
   parochial filter keeps it from copying anyone else.
10. **Where nothing holds a majority in place, adoption falls back to where
    saving stops paying.** Once enough groups save water the shortage
    disappears and saving stops paying for the individual. Sanctions hold a
    seeded majority well above the share the commons needs (mean adoption
    0.92; without sanctions 0.52); in the extreme scenario, where the group
    that leaves is loose and under little norm pressure, adoption ends within
    a few hundredths of the threshold. The sustained share alone can mislead
    there; the adoption in each group and the adoption gap do not.

11. **The conclusions survive the calibration; the success rates do not.**
    Moving the conformity exponent, the value of saved water and the
    payoff-learning slope down and up changes single-seed success from 8% to
    40%, but in all six runs tightness hurts, weak pioneers (almost) never
    succeed, parochialism matters only for an introduced practice, seeding at
    scarcity beats plenty, and the best starting groups are loose and not
    weak.
12. **Outside support explains why introduction can beat origination.**
    With tight neighbours, introduction's 13-point advantage disappears
    without the subsidy and demonstrators (`--no-support`), and the two modes
    become indistinguishable.
13. **Left to what pays privately, adoption stops just below the threshold.**
    Without conformity in the extreme scenario, adoption settles just under
    the share the commons needs at every level of stress tried, leaving a
    small shortage (up to about 5%); with less stress it stops lower.
    Holding a practice above the threshold takes sanctions. Near the
    threshold, 500 steps is not always long enough for the outcome to settle.
14. **Under mild stress, the value of saved water is the barrier.** Weakening
    conformity does not let a single seed succeed (0%); valuing saved water
    more highly does (34 to 40%, every group 89%), with the same patterns as
    under severe stress.
15. **Which barrier binds depends on the calibration.** With strong
    conformity (θ = 2), equal water shares barely help (8% → 12%), while
    switching conformity off lifts single seeds to 37 to 49%.
16. **Under mild stress the same mechanisms are at work.** Where mild stress
    is winnable (saved water valued highly), equal water shares remove the
    effect of power completely, and switching conformity off almost removes
    the effect of tightness.
17. **A longer horizon keeps the conclusions but moves the best start.** Over
    2,000 steps instead of 500 every sign holds, but the tightness effect
    shrinks (−0.44 → −0.26): neighbours of a tight group pick the practice
    up given time, and loose pioneers more often end just below the
    threshold. Middling groups then do as well as loose ones.

Best origin under severe stress: a loose, mid-power group (sustained in about
95% of runs at 500 steps, originating or introduced); about ten such profiles
are equally good, and their order changes between seeds. Over 2,000 steps a
middling, mid-power group does as well. The scenario groups are invented;
they are not a model of any real place.

### Which field data can tell the mechanisms apart (0.2.3–0.2.4)

The runs found two barriers, conformity and unequal water shares, and which
one binds depends on the calibration. `miras commons identify` asks which
study designs could estimate both from field data. With 12,000 simulated
studies per starting point (5 waves, `docs/commons-identifiability.md` and
`docs/commons-results-v024.md`):

| design | example scenario θ | extremes.json θ | water shares γ (example / extremes) |
| --- | --- | --- | --- |
| `survey` (one survey of adoption) | 0.23 to 0.38 | 0.13 | 0.46–0.59 / 0.79 |
| `survey+water` (+ delivery records) | 0.32 to 0.41 | 0.14 | 0.87–0.97 / 0.94 |
| `panel` (five survey waves) | 0.38 to 0.57 | 0.29 | 0.56–0.69 / 0.86 |
| `panel+water` (five waves + records) | 0.49 to 0.62 | 0.35 | 0.97–0.99 / 0.97 |
| `network` (endline + network questions) | 0.55 to 0.69 | 0.38 | 0.56–0.66 / 0.82 |
| `panel+network` (five waves + network) | 0.72 to 0.83 | 0.74 | 0.63–0.75 / 0.89 |
| `panel+water+network` (five waves + both) | **0.73 to 0.84** | **0.74** | **0.97–0.98 / 0.97** |

(Contraction: share of prior uncertainty removed; 90% coverage 0.81 to 0.97
at 5 waves.) Water records measure the shares almost completely. Adoption
surveys alone recover conformity only about half way (and only 0.13 to 0.35
in the extreme groups, where conformity decides the outcome). Adding network
questions—whom adopters learned from and whether switchers moved toward
their group's majority—solves this: five-wave `panel+water+network` lifts θ
contraction to **0.74** even in the extreme groups and **0.73 to 0.84** in
the example scenario, with no `NOT_IDENTIFIED` or `EQUIFINALITY` findings.
At ten waves, the network panels grow to 90–160 summary columns where
rejection ABC's 90% coverage drops to 0.71–0.80 at 12,000 simulations, so
five waves with water records and network questions is the well-calibrated
design.

**How runs end, and specification variants (0.2.4).** Extending scenarios to
2,000 steps (now the default for `miras commons scenario`) settles 96 to
100% of runs in `examples/extremes.json` (up from 12–58% at 500 steps) in
about a minute on 8 cores. For the optional variants (`docs/commons-results-v024.md`):
active rejection of owned traits (`--on ownership_rejection`, D4c) collapses
single-seed sustainability in severe-stress E1 from 25% to 0% while leaving
unowned every-group seeding at 98%; targeting elite first adopters with
within-group prestige (`--on within_group_status --target elite`, D3b)
outperforms peripheral seeding when starting in tight Highland; and power
imposition (`--on power_imposition`, D8) carries adoption downward to weaker
groups (Riverside 0.03 → 0.73–0.92 in the example scenario) without breaking
more powerful holdouts.

### What comes next

Details in `ROADMAP.md`: additional diagnostic findings (`UNDERPOWERED`,
`MISCALIBRATED`, `WEAK_SUMMARY`), three-way equifinality, simulation-based
inference (`sbi`) for high-dimensional network panels, first-class
longitudinal designs, and a JAX backend.

**Checked before use.** Nine verification checks with known answers pass (`tests/test_commons.py`):
the stock drains and the first shortage arrives at the exact predicted step;
universal adoption sustains the commons if and only if ρ ≥ 1 − δ; rationing
conserves water and honours power-weighted shares; adoption declines as the
replicator equation predicts when water is plentiful; under rationing, adoption
settles where the shortage equals the cost; conformity alone removes
minorities and fixes majorities; identical groups make the seed group
irrelevant; fully parochial groups never take up another group's trait; and
runs reproduce and resume exactly.

**Calibration matters, and is documented.** The first pilot showed that with
the draft defaults the innovation died in every moderately tight population,
and that seeding during plenty failed whatever the group. The defaults were
recalibrated so a mid-level population sits near its tipping point, and
seeding timing became an experimental factor (amendments A1 to A4 in the model
specification). Results are conditional on that calibration.

## Provenance

An identifiability report is an experiment: it depends on seeds, priors,
summaries and library versions. With [daftar](https://pypi.org/project/daftar/)
installed:

```python
report = miras.identify(study, priors, track=True, label="fst-only-design")
```

records the priors, summaries, miras version and environment, and the
contraction of every parameter, so two reports can be compared with
`daftar diff` rather than eyeballed. The paper workflows take `--track`.
Without daftar this is a no-op with a warning, never an error.

---

## Optional extras

```
pip install "miras[plot]"         # matplotlib: report.plot(), figures
pip install "miras[stan]"         # cmdstanpy; then install CmdStan itself (below)
pip install "miras[provenance]"   # daftar
pip install "miras[paper]"        # everything the paper workflows need
pip install "miras[all]"
```

`miras doctor` shows which of these work in the current environment.

### Installing CmdStan

`miras[stan]` installs cmdstanpy, the Python interface. The Stan compiler
itself (CmdStan) is a separate one-time install that downloads and builds it
(a few minutes):

```
install_cmdstan
miras doctor          # CmdStan should now show "ok"
```

On macOS you need Apple's command-line tools first (`xcode-select --install`).

If the download fails with `SSL: CERTIFICATE_VERIFY_FAILED`, your Python does
not use the system's certificates (common with the python.org installer on
macOS). Either run the certificate installer that came with Python, once:

```
open "/Applications/Python 3.11/Install Certificates.command"
```

or point Python at certifi's bundle for the current terminal session:

```
export SSL_CERT_FILE="$(python -m certifi)"
install_cmdstan
```

`python -m cmdstanpy.install_cmdstan` also works but prints a harmless
`RuntimeWarning`; the `install_cmdstan` command does the same without it.
Compiled models are cached in `~/.cache/miras` (override with `MIRAS_CACHE`),
so the first run of each Stan workflow spends a few extra seconds compiling.

---

## Tests

```
pip install -e ".[dev]"        # or: pip install "miras[all]" pytest
pytest -q                      # engine vs. theory, detectors vs. ground truth
pytest -q --run-slow           # also fits Stan models (needs CmdStan)
```

Expected: `170 passed, 1 skipped` (the skip is the slow Stan test; without
daftar installed, `169 passed, 2 skipped`). With CmdStan installed,
`pytest -q -m slow --run-slow` runs the slow Stan integration test (`1 passed`). The core install (numpy only)
also works: tests that need matplotlib, pandas or daftar skip themselves.

The detector tests are the ones that matter. Toy simulators with known
identifiability (a product, sum or ratio of two parameters; an irrelevant
parameter; identified, weakly identified and strongly correlated cases) score
each detector in both directions: it must fire where the confound exists and
stay quiet where it does not. See `TESTING.md`.

---

## Status

Research prototype, honestly labelled.

- The thresholds that turn posterior geometry into findings are calibrated on
  toy problems with known answers, not yet on a broad set of real designs.
- Rejection ABC widens posteriors; a parameter can look less identified than
  it is when the reference table is small. Coverage is reported so you can see
  when that happens; more simulations or `method="smc"` sharpen it.
- Equifinality is detected between pairs of parameters; three-way trade-offs
  are on the roadmap.
- Stan fits are checked for convergence and failures are reported loudly.
  The 0.2.4 5-seed initialisation study showed `--init-radius 0.5` prevented
  stuck chains on the longitudinal model (0/20 stuck chains vs 1/20 at
  default 2.0) and it is now the default; whether R/`rstan` shows the same
  rate has not yet been run directly (`scripts/check_rstan_stuck.R` is
  provided).
- Not yet done, and what would decide whether this is useful: applying it to
  published cultural-evolution study designs and checking its verdicts against
  what those studies could and could not conclude.

See `ROADMAP.md`.

## Licence

Apache 2.0. Portions derived from the CC0-licensed Cultural Evolution Workflow
(Deffner et al. 2024); see `NOTICE`.
