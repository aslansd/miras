# miras.commons: model reference

A compact reference to the model in `miras.commons`. The full design
document, with the reasoning behind every choice, is the *miras.commons
model specification* (September 2026, with amendments A1 to A4;
`docs/commons-specification.pdf`); this file records what the code
implements. What the runs found is in `docs/commons-findings.md`.

Several groups share one resource (for example water). An innovation lets an
adopter use a fraction δ less of it, at a cost κ. Groups differ in tightness,
in-group altruism, out-group parochialism, wealth, political power and
contact. The innovation is seeded in one group, either originating there
(owned by that group) or introduced from outside (owned by "outside", with an
optional subsidy and outside demonstrators), during plenty or at the onset of
scarcity.

## One step

1. **Recharge**: R ← min(K, R + I), with I = ρ N d₀ and K = storage × I.
2. **Harvest**: demand dᵢ = d₀(1 − δ aᵢ); H = min(D, R). In a shortage, groups
   get water in proportion to N_g p_g^γ, capped at their demand, excess passed
   on (water-filling); within a group everyone gets an equal quota, capped at
   their demand.
3. **Payoffs**: service sᵢ = min(1, hᵢ/dᵢ) (efficiency) or hᵢ/d₀ (sufficiency);
   πᵢ = b sᵢ − κᵢ aᵢ − σᵢ, with κᵢ = κ(1 − φ[subsidy on]) / w_g^ε and a
   sanction σᵢ = τ_g σ_max (2 f_maj − 1) for deviating from the group majority.
   Learners act on uᵢ = πᵢ + α_in,g ω_g λ(R) δ d₀ aᵢ, where ω_g is the group's
   entitlement share and λ(R) = λ₀(1 − R/K).
4. **Learning** (a fraction p_learn of each group):
   - experiment with probability μ(1 − η τ_g): drop the innovation, or try it
     if it is present in the learner's group (amendment A1);
   - otherwise, with probability τ_g, a conformist event: sample n group
     members, adopt with probability f^θ / (f^θ + (1 − f)^θ);
   - otherwise one model: from another group with probability c_g (chosen in
     proportion to N_h p_h^β; outside demonstrators are an extra source for the
     seed group while support lasts), kept with probability 1 − α_out,g, else an
     in-group model; switch with probability clip(β_s (u_model − uᵢ), 0, 1);
   - adopting a trait owned by another group is multiplied by 1 − ζ α_out,g
     (1 − ζ_ext α_out,g for an outside-owned trait, in every group).
5. **Update** everyone at once and record adoption per group, stock, shortage,
   mean payoffs, (0.2.3) each group's shortfall (1 − water received / water
   demanded) and (0.2.4) per-group, per-step learning-event counts (`events`:
   conformist/payoff/experimentation counts, switches, in-group social
   adoptions, and switches toward the group majority; count-only, drawing no
   random numbers).

Sustainability threshold: demand ≤ recharge exactly when the adoption share
reaches A* = (1 − ρ)/δ.

## Amendments after the pilot (27 September 2026)

| # | Change |
| --- | --- |
| A1 | Experimentation can drop the innovation anywhere but try it only where it is already present (the no-innovation reference now has no adopters). |
| A2 | Seeding timing is an experimental factor: during plenty (full store) or at the onset of scarcity (empty store). |
| A3 | Recalibrated defaults so a mid-level population sits near its tipping point: β_s 1 → 10, θ 3 → 1.5, λ₀ 1 → 4. Results are conditional on this calibration. |
| A4 | Verification V1 made exact: first shortage at step ⌊(K − D)/(D − I)⌋ + 1. |

## Outcomes

Over the last 100 steps: *sustained* (mean adoption ≥ A* and mean shortage
below the collapse threshold), *collapsed*, mean adoption and the *adoption
gap* (mean adoption − A*), reach, payoff inequality, adoption in the seed
group and elsewhere, and time to A*. From 0.2.3 also *low shortage* (mean
shortage below 2%, whatever the adoption: runs that end just under A* with a
small shortage are not "sustained" but are not failing either) and the
*adoption drift* between the last two 100-step windows, with *settled*
meaning a drift below 0.02 (the noise between windows of a settled run is
below 0.01). An unsettled run's outcome is provisional.

## Mechanism switches

Every default mechanism can be switched off (`Mechanisms().without(...)`, or
`--off` on the command line), and optional specification variants can be
switched on (`Mechanisms().with_enabled(...)`, or `--on` on the command line):
`tight_conformity`, `tight_sanctions`, `tight_caution`, `ingroup_value`,
`outgroup_filter`, `ownership_bias`, `ownership_rejection` (off by default:
D4c), `wealth_cost`, `power_prestige`, `power_share`, `within_group_status`
(off by default: D3b, paired with `--target elite|peripheral`), and
`power_imposition` (off by default: D8, powerful adopting groups compel
adoption in weaker groups).

## Parameter overrides (0.2.2)

Any field of `Learning`, `Innovation` and `Resource` below can be changed for
a run without editing code: `--set learning.theta=2 --set innovation.cost=0.2`
on `miras commons e1` or `miras commons scenario` (repeatable). For E1 the
water stress stays a condition (`--rho`); in a scenario `--set resource.rho=...`
overrides the file. Overrides are part of the output file names
(`...-set-theta2-cost0.2_summary.csv`) and of the checkpoint key.

## Defaults (generated from the code)

This section is generated from the dataclasses in `miras/commons/model.py`; `tests/test_commons.py::test_reference_doc_matches_code` fails if it goes stale.

### `Group`

| field | default |
| --- | --- |
| `name` | `'group'` |
| `size` | `200` |
| `tightness` | `0.5` |
| `altruism` | `0.5` |
| `parochialism` | `0.5` |
| `wealth` | `1.0` |
| `power` | `1.0` |
| `contact` | `0.1` |

### `Innovation`

| field | default |
| --- | --- |
| `saving` | `0.4` |
| `cost` | `0.1` |
| `wealth_scaling` | `1.0` |
| `efficiency` | `True` |

### `Resource`

| field | default |
| --- | --- |
| `rho` | `0.85` |
| `storage` | `20.0` |
| `demand` | `1.0` |
| `collapse_threshold` | `0.1` |

### `Learning`

| field | default |
| --- | --- |
| `p_learn` | `0.1` |
| `n_conform` | `10` |
| `theta` | `1.5` |
| `beta_s` | `10.0` |
| `mu` | `0.01` |
| `eta` | `0.8` |
| `beta_prestige` | `1.0` |
| `gamma_share` | `1.0` |
| `sigma_max` | `0.3` |
| `lambda0` | `4.0` |
| `service_value` | `1.0` |
| `zeta` | `0.5` |
| `zeta_ext` | `0.5` |
| `status_sigma` | `1.0` |
| `beta_status` | `1.0` |
| `imposition_rate` | `0.05` |
| `imposition_threshold` | `0.5` |

### `Mechanisms`

| field | default |
| --- | --- |
| `tight_conformity` | `True` |
| `tight_sanctions` | `True` |
| `tight_caution` | `True` |
| `ingroup_value` | `True` |
| `outgroup_filter` | `True` |
| `ownership_bias` | `True` |
| `ownership_rejection` | `False` |
| `wealth_cost` | `True` |
| `power_prestige` | `True` |
| `power_share` | `True` |
| `within_group_status` | `False` |
| `power_imposition` | `False` |

### `Seeding`

| field | default |
| --- | --- |
| `mode` | `'originate'` |
| `group` | `0` |
| `timing` | `'scarcity'` |
| `fraction` | `0.05` |
| `support` | `True` |
| `subsidy` | `0.5` |
| `subsidy_steps` | `100` |
| `demo_prestige` | `2.0` |
| `demo_steps` | `100` |
| `target` | `'random'` |

