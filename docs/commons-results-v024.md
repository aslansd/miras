# miras 0.2.4 results summary (December 2026)

Complete results from the 0.2.4 verification and experiment runs on an 8-core
Apple Silicon Mac (Python 3.11, CmdStan 2.40). Covers:

- **(a)** `miras commons identify` with the new network designs (`network`,
  `panel+network`, `panel+water+network`) across all six 0.2.3/0.2.4 studies;
- **(b)** Scenario horizon comparison: 2,000-step default vs 500 steps;
- **(c)** Specification variants: D4c (`ownership_rejection` on severe-stress
  E1), D3b (`within_group_status` + `--target elite` vs `peripheral`), and D8
  (`power_imposition`);
- **(d)** `miras.paper`: 5-seed longitudinal Stan initialisation study
  (`default` vs `0.5`), full-scale converged Fig. 4 refit, resumable parallel
  `--identify` verification, and ABC checkpointing smoke test.

Test suite: `pytest -q` → **170 passed, 1 skipped** (39.5 s);
`pytest -q -m slow --run-slow` → **1 passed** (2 min 19 s).

---

## (a) Network identifiability (`miras commons identify`)

Each run built one 12,000-simulation reference table (500 steps, 100
respondents per group, 100 test datasets, 5% ABC acceptance) and evaluated
all seven designs on that table.

```
miras commons identify examples/extremes.json --mode all --cores 8
miras commons identify examples/extremes.json --mode all --waves 10 --cores 8
miras commons identify --seed-group Valley --cores 8
miras commons identify --seed-group Valley --waves 10 --cores 8
miras commons identify --seed-group Highland --cores 8
miras commons identify --mode all --cores 8
```

### Extreme groups (`examples/extremes.json`, every group seeded at scarcity)

**5 waves (steps 100, 200, 300, 400, 500):**

| design | cols | θ contraction (cov) | γ contraction (cov) | λ₀ contraction (cov) | findings |
| --- | --- | --- | --- | --- | --- |
| survey | 4 | 0.13 (0.88) | 0.79 (0.93) | 0.40 (0.92) | `NOT_IDENTIFIED (theta)` |
| survey+water | 8 | 0.14 (0.89) | 0.94 (0.88) | 0.63 (0.94) | `NOT_IDENTIFIED (theta)` |
| panel | 20 | 0.29 (0.93) | 0.86 (0.91) | 0.57 (0.93) | none |
| panel+water | 40 | 0.35 (0.86) | 0.97 (0.86) | 0.80 (0.95) | none |
| network | 12 | 0.38 (0.91) | 0.82 (0.94) | 0.48 (0.88) | none |
| panel+network | 60 | **0.74** (0.88) | 0.89 (0.83) | 0.65 (0.81) | none |
| panel+water+network | 80 | **0.74** (0.86) | **0.97** (0.81) | **0.83** (0.87) | none |

**10 waves (steps 50, 100, ..., 500):**

| design | cols | θ contraction (cov) | γ contraction (cov) | λ₀ contraction (cov) | findings |
| --- | --- | --- | --- | --- | --- |
| survey | 4 | 0.14 (0.89) | 0.79 (0.91) | 0.39 (0.95) | `NOT_IDENTIFIED (theta)` |
| survey+water | 8 | 0.14 (0.89) | 0.94 (0.88) | 0.65 (0.91) | `NOT_IDENTIFIED (theta)` |
| panel | 40 | 0.39 (0.89) | 0.88 (0.91) | 0.60 (0.90) | none |
| panel+water | 80 | 0.52 (0.89) | 0.98 (0.82) | 0.84 (0.84) | none |
| network | 12 | 0.29 (0.88) | 0.81 (0.94) | 0.45 (0.91) | none |
| panel+network | 120 | 0.77 (0.79) | 0.89 (0.78) | 0.69 (0.77) | none |
| panel+water+network | 160 | 0.79 (0.77) | 0.98 (0.71) | 0.85 (0.80) | none |

### Example scenario (`Highland`, `Valley`, `Riverside`, scarcity)

**Introduced into Valley, 5 waves:**

| design | cols | θ contraction (cov) | γ contraction (cov) | λ₀ contraction (cov) | findings |
| --- | --- | --- | --- | --- | --- |
| survey | 3 | 0.25 (0.90) | 0.53 (0.92) | 0.30 (0.93) | `NOT_IDENTIFIED (theta, lambda0)` |
| survey+water | 6 | 0.32 (0.88) | 0.96 (0.91) | 0.52 (0.92) | `NOT_IDENTIFIED (theta)` (γ > 0.703) |
| panel | 15 | 0.38 (0.91) | 0.66 (0.88) | 0.41 (0.95) | `NOT_IDENTIFIED (lambda0)` |
| panel+water | 30 | 0.51 (0.92) | 0.98 (0.87) | 0.61 (0.92) | none |
| network | 9 | 0.61 (0.94) | 0.65 (0.96) | 0.41 (0.92) | `NOT_IDENTIFIED (lambda0)` |
| panel+network | 45 | **0.80** (0.84) | 0.72 (0.89) | 0.49 (0.94) | none |
| panel+water+network | 60 | **0.82** (0.82) | **0.98** (0.86) | **0.69** (0.89) | none |

**Introduced into Valley, 10 waves:**

| design | cols | θ contraction (cov) | γ contraction (cov) | λ₀ contraction (cov) | findings |
| --- | --- | --- | --- | --- | --- |
| survey | 3 | 0.25 (0.90) | 0.53 (0.93) | 0.29 (0.94) | `NOT_IDENTIFIED (theta, lambda0)` |
| survey+water | 6 | 0.33 (0.91) | 0.96 (0.89) | 0.53 (0.92) | `NOT_IDENTIFIED (theta)` (γ > 1.33) |
| panel | 30 | 0.49 (0.85) | 0.69 (0.91) | 0.45 (0.94) | `NOT_IDENTIFIED (lambda0)` |
| panel+water | 60 | 0.58 (0.92) | 0.99 (0.84) | 0.66 (0.92) | none |
| network | 9 | 0.51 (0.91) | 0.61 (0.91) | 0.40 (0.93) | `NOT_IDENTIFIED (lambda0)` |
| panel+network | 90 | 0.81 (0.72) | 0.71 (0.82) | 0.56 (0.87) | none |
| panel+water+network | 120 | 0.83 (0.77) | 0.99 (0.71) | 0.74 (0.88) | none |

**Introduced into Highland, 5 waves:**

| design | cols | θ contraction (cov) | γ contraction (cov) | λ₀ contraction (cov) | findings |
| --- | --- | --- | --- | --- | --- |
| survey | 3 | 0.23 (0.89) | 0.46 (0.89) | 0.23 (0.96) | `NOT_IDENTIFIED (theta, lambda0)` |
| survey+water | 6 | 0.32 (0.86) | 0.97 (0.88) | 0.39 (0.96) | `NOT_IDENTIFIED (theta, lambda0)` |
| panel | 15 | 0.44 (0.92) | 0.56 (0.86) | 0.34 (0.95) | `NOT_IDENTIFIED (lambda0)` |
| panel+water | 30 | 0.49 (0.89) | 0.99 (0.88) | 0.52 (0.93) | none |
| network | 9 | 0.55 (0.92) | 0.56 (0.90) | 0.34 (0.92) | `NOT_IDENTIFIED (lambda0)` |
| panel+network | 45 | **0.72** (0.92) | 0.63 (0.82) | 0.46 (0.91) | none |
| panel+water+network | 60 | **0.73** (0.90) | **0.98** (0.88) | **0.61** (0.93) | none |

**Every group seeded (`--mode all`), 5 waves:**

| design | cols | θ contraction (cov) | γ contraction (cov) | λ₀ contraction (cov) | findings |
| --- | --- | --- | --- | --- | --- |
| survey | 3 | 0.38 (0.89) | 0.59 (0.94) | 0.31 (0.97) | `NOT_IDENTIFIED (lambda0)` |
| survey+water | 6 | 0.41 (0.91) | 0.87 (0.93) | 0.53 (0.95) | none |
| panel | 15 | 0.57 (0.93) | 0.69 (0.91) | 0.42 (0.95) | `NOT_IDENTIFIED (lambda0)` |
| panel+water | 30 | 0.62 (0.92) | 0.97 (0.89) | 0.65 (0.93) | none |
| network | 9 | 0.69 (0.90) | 0.66 (0.94) | 0.44 (0.95) | `NOT_IDENTIFIED (lambda0)` |
| panel+network | 45 | **0.83** (0.90) | 0.75 (0.85) | 0.54 (0.88) | none |
| panel+water+network | 60 | **0.84** (0.86) | **0.97** (0.88) | **0.72** (0.90) | none |

**Takeaway:** All four 0.2.3 columns reproduce their November 2026 numbers
exactly. Five-wave `panel+water+network` recovers both barriers strongly
(θ: 0.73–0.84, γ: 0.97–0.98) with honest 90% coverage (0.81–0.93), including
in `examples/extremes.json` where adoption surveys failed. Ten waves of
network panels (90–160 columns) run into rejection ABC's curse of
dimensionality at 12,000 simulations (coverage 0.71–0.80).

---

## (b) Longer scenario horizon (2,000 steps vs 500 steps)

```
miras commons scenario examples/commons_scenario.json --cores 8
miras commons scenario examples/extremes.json --cores 8
miras commons scenario examples/extremes.json --steps 500 --cores 8
```

- `examples/commons_scenario.json` (800 runs, 2,000 steps, 75 s): **98–100%
  settled** in every cell (only Valley adopts, 0.61–0.99; Highland 0.01–0.03;
  Riverside 0.00–0.05; 0% sustained).
- `examples/extremes.json` (1,000 runs, ~1 min at 2,000 steps vs 27 s at 500
  steps):

| timing & seeding | settled (500 → 2,000) | Marginal adoption (500 → 2,000) | mean adoption (500 → 2,000) |
| --- | --- | --- | --- |
| plenty: every group | 12% → **100%** | 0.74 → 0.85 | 0.43 → 0.46 |
| plenty: Open originate | 12% → **96%** | 0.66 → 0.79 | 0.40 → 0.44 |
| plenty: Dominant originate | 80% → **100%** | 0.13 → 0.17 | 0.08 → 0.09 |
| scarcity: every group | 28% → **100%** | 0.79 → 0.85 | 0.45 → 0.46 |
| scarcity: Open originate | 12% → **100%** | 0.75 → 0.83 | 0.44 → 0.46 |
| scarcity: Dominant originate | 28% → **98%** | 0.48 → 0.61 | 0.30 → 0.34 |
| scarcity: Closed originate | 58% → **98%** | 0.29 → 0.38 | 0.19 → 0.21 |

2,000 steps settles 96–100% of every cell at minimal runtime cost (~1 min),
confirming 2,000 as the right default for `miras commons scenario`.

---

## (c) Specification variants (D4c, D3b, D8)

### D4c: Active rejection of owned traits (`--on ownership_rejection`)

```
miras commons e1 --rho 0.7 --reps 25 --on ownership_rejection --cores 8
miras commons analyze commons_output/e1-rho0.7_summary.csv     commons_output/e1-rho0.7-on-ownership_rejection_summary.csv
```

Runtime: 27 minutes (48,800 runs on 8 cores).

| run | rho | no innovation | every group | originate | introduce | best single profile | adoption gap (single seeds) | settled (single seeds) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e1-rho0.7` | 0.7 | 0% | 98% | 25% | 25% | 100% | −0.43 | 66% |
| `e1-rho0.7-on-ownership_rejection` | 0.7 | 0% | 98% | **0%** | **0%** | **0%** | **−0.69** | **99%** |

Adding the per-step utility penalty for carrying an owned trait completely
eliminates single-seed sustainability across all 1,944 seed profiles (mean
adoption effects shrink to −0.16/−0.08 for tightness and 0.00/+0.01 for
power), while unowned every-group seeding stays at 98%.

### D3b: Targeted first adopters (`--on within_group_status --target elite|peripheral`)

```
miras commons scenario examples/commons_scenario.json --on within_group_status --target elite --cores 8
miras commons scenario examples/commons_scenario.json --on within_group_status --target peripheral --cores 8
```

Runtime: ~1 minute each (800 runs × 2,000 steps on 8 cores).

| timing & seeding | Valley adoption (baseline / elite / peripheral) | sustained (baseline / elite / peripheral) |
| --- | --- | --- |
| plenty: Highland originate | 0.61 / **0.77** / 0.69 | 0% / **2%** / 2% |
| plenty: Highland introduce | 0.71 / **0.71** / 0.55 | 0% / 0% / 0% |
| plenty: Valley originate | 0.81 / **0.87** / 0.83 | 0% / 0% / 0% |
| scarcity: Highland originate | 0.93 / **0.99** / 0.81 | 0% / 0% / 0% |
| scarcity: Highland introduce | 0.99 / **0.99** / 0.71 | 0% / 0% / 0% |

Within-group prestige with elite targeting beats peripheral targeting in
every Highland-seeded condition and produces the first sustained runs (2%) in
the example scenario.

### D8: Imposition by powerful groups (`--on power_imposition`)

```
miras commons scenario examples/commons_scenario.json --on power_imposition --cores 8
miras commons scenario examples/extremes.json --on power_imposition --cores 8
```

Runtime: ~1 minute each (2,000 steps on 8 cores).

**Example scenario (`examples/commons_scenario.json`, scarcity):**

| seeding | Highland (p=2.0) | Valley (p=1.0) | Riverside (p=0.5) | overall adoption | shortage |
| --- | --- | --- | --- | --- | --- |
| every group (base → D8) | 0.03 → 0.03 | 0.99 → 0.99 | 0.04 → **0.92** | 0.33 → **0.53** | 0.19 → **0.11** |
| Valley introduce (base → D8) | 0.01 → 0.01 | 0.99 → 0.99 | 0.03 → **0.81** | 0.32 → **0.50** | 0.20 → **0.13** |
| Highland introduce (base → D8) | 0.01 → 0.01 | 0.99 → 0.99 | 0.03 → **0.76** | 0.32 → **0.49** | 0.20 → **0.13** |
| Highland originate (base → D8) | 0.03 → 0.03 | 0.93 → 0.93 | 0.03 → **0.73** | 0.31 → **0.47** | 0.20 → **0.14** |

In `examples/extremes.json`, adopting Open (p=1.0) lifts Marginal (p=0.3)
slightly (e.g. `every group` 0.85 → 0.87, `Dominant originate` scarcity
0.48 → 0.64 vs 0.61 at 2,000 steps), while Dominant (p=3.0) and Closed
(p=1.0) stay at 0.00 because neither is weaker than an adopting group.

---

## (d) Paper workflows (`miras.paper`)

### 1. Five-seed longitudinal Stan initialisation study (`--init-study`)

```
miras paper longitudinal --init-study 5 --init-radii default --cores 4 --outdir output
miras paper longitudinal --init-study 5 --init-radii 0.5 --cores 4 --outdir output
miras paper longitudinal --init-study 5 --init-radii default,0.5 --cores 4 --outdir output
```

Re-scored on the identified parameters `(logit_mu, log_theta, age_effects)`
vs full-model `max_rhat_all` (9,215 observations from 476 participants, 4
chains × 3,000 iterations each):

| init_radius | seed | converged | R-hat (identified) | R-hat (all params) | divergences | suspect chains |
| --- | --- | --- | --- | --- | --- | --- |
| default (2.0) | 1 | **False** | **1.5998** | 1.6194 | **1500** | `[0]` (chain 1 stuck) |
| default (2.0) | 2 | True | 1.0039 | 1.0285 | 0 | `[]` |
| default (2.0) | 3 | True | 1.0034 | 1.0463 | 0 | `[]` |
| default (2.0) | 4 | True | 1.0024 | 1.0370 | 0 | `[]` |
| default (2.0) | 5 | True | 1.0042 | 1.1211 | 0 | `[]` |
| **r0.5** | 1 | **True** | 1.0033 | 1.0252 | 0 | `[]` |
| **r0.5** | 2 | **True** | 1.0032 | 1.0529 | 0 | `[]` |
| **r0.5** | 3 | **True** | 1.0046 | 1.2808 | 0 | `[]` |
| **r0.5** | 4 | **True** | 1.0052 | 1.1769 | 0 | `[]` |
| **r0.5** | 5 | **True** | 1.0028 | 1.0798 | 0 | `[]` |

Summary: `default` converged on **4/5 fits** (1/20 chains stuck); `r0.5`
converged on **5/5 fits** (0/20 chains stuck, 0 divergences across all 20
chains). On every non-stuck fit, elevated `R-hat (all)` came exclusively from
the additive `logit_m + age_offsets` GP offset ridge (`age_offsets[18]`
1.0252, `logit_m` 1.0246 vs `logit_mu` 1.0004, `log_theta` 1.0012,
`age_effects` max 1.0033 on `r0.5` seed 1).

### 2. Full-scale Fig. 4 refit with the new default (`--init-radius 0.5`)

```
miras paper longitudinal --refit --cores 8 --outdir output
```

- Stan fit (1 h 45 min 05 s): **`max R-hat = 1.003`, `divergent transitions = 0`**
- Posterior means: **μ = 0.102** (true 0.1), **θ = 3.06** (true 3.0)
- Checkpointed posterior simulations (300 runs, 2 min): wrote clean,
  converged `output/TimeSeries.pdf`.

### 3. Resumable, parallel `--identify` and ABC checkpoint smoke test

- **Quick resume check** (`--quick --identify 4` then `--identify 6` on 8
  cores): datasets 1–4 loaded immediately as `cached`, datasets 5–6 ran in
  parallel in ~75 s, 0 divergences across all 6 fits.
- **Medium-scale 9-dataset check** (`150 participants × 15 years`, 1,200
  iterations, 8 cores): ran 2 fits × 4 chains concurrently and cached all 9
  datasets. With 600 warm-up iterations, 2/9 datasets passed `R-hat ≤ 1.01`
  with 0 divergences (contraction μ = 1.00, θ = 0.99), 4/9 had 0 divergences
  with `R-hat` 1.015–1.042, and the 3 datasets at θ = 3.0 had 45–126
  scattered divergences (0 stuck chains), confirming that θ = 3.0 needs more
  warm-up or data than 150×15 at 600 warm-up.
- **ABC checkpointing smoke test** (`miras paper abc --quick --cores 4`):
  completed in ~15 s and wrote `output_abc_smoke/abc_result.png`.
