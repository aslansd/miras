# miras.commons: what the runs show

This is the curated summary of every `miras.commons` run so far: 42 full runs
on an 8-core Mac in September and October 2026 (miras 0.2.0 to 0.2.2, which
give identical numbers for the same seed and settings), seven runs in
November with 0.2.3 (six identifiability studies and one E1 rerun), and
fourteen runs in December with 0.2.4 (six network-identifiability studies,
three horizon-check scenarios, one D4c E1 run, and four D3b/D8 scenario runs). The tables behind each statement
are in the `commons-results-*.md` files next to this one, and every one of
them can be regenerated from `commons_output/` with `miras commons analyze`.

**How to read the numbers.** "Sustained" means that over the last 100 of 500
steps, adoption stays at or above the share A* the commons needs
(A* = (1 − ρ)/δ, 0.75 under severe stress) and the shortage stays below the
collapse threshold. Percentages are averages over cells of 50-run means.
Severe stress is ρ = 0.7 (recharge covers 70% of demand without the
innovation), mild stress ρ = 0.85. All results depend on the calibration
(specification amendment A3): read the comparisons, not the exact
percentages. The groups in the scenarios are invented and are not a model of
any real place or community.

## The runs

| set | runs | what it asks | tables |
|---|---|---|---|
| pilot | 1 | which regimes occur | – |
| E1 | 1 (3,904 cells) | which seed group works best, in which mode and when | `commons-results-e1.md` |
| E3 knockouts | 6 | which mechanism carries each effect | `commons-results-knockouts.md` |
| E1b backgrounds | 7 | how much the other groups matter | `commons-results-backgrounds.md` |
| cross-checks | 2 | do the background effects run through the same mechanisms? | `commons-results-crosschecks.md` |
| replication | 2 | are the effects larger than Monte Carlo noise? | `commons-results-replication.md` |
| scenarios (E2) | 4 | invented groups, and four extreme groups with two knockouts | `commons-results-scenarios.md` |
| calibration sensitivity | 6 | do the conclusions survive other values of β_s, θ and λ₀? | `commons-results-sensitivity.md` |
| open questions | 5 | introduction support; the parochial filter; the threshold | `commons-results-open-questions.md` |
| identifiability | 6 | which field designs recover conformity and water shares; bigger surveys, more waves, another society | `commons-identifiability.md` |
| E1 with 0.2.3 outcomes | 1 | how E1's runs end: settled or still changing | `commons-results-followups.md` (f) |
| follow-ups | 8 | calibration under mild stress; knockouts at θ = 2 and under mild stress; longer horizons | `commons-results-followups.md` |
| network identifiability (0.2.4) | 6 | do network questions recover conformity, including in extreme groups? | `commons-identifiability.md`, `commons-results-v024.md` |
| scenario horizons & variants (0.2.4) | 8 | 2,000-step scenario convergence; D4c rejection (E1), D3b elite/peripheral targeting, D8 power imposition | `commons-results-v024.md` |

The severe-stress runs (1,952 cells × 50 runs) took 63 to 79 minutes each on
8 cores, about half that with 25 runs per cell (the sensitivity runs); a
scenario takes under a minute.

## Findings

### Seeding and timing

1. **Under mild stress no single seed group sustains the commons** (0%, in
   every mode, timing and condition). Only seeding every group does, and only
   if it happens as shortages begin (63%) rather than during plenty (4%).
   With loose neighbours single seeds sometimes succeed (12 to 17%).
2. **Under severe stress timing matters less**: 93% vs 100% when every group
   is seeded, 21–23% vs 27–30% for single seeds (plenty vs scarcity).
3. **The best place to start under severe stress** is a loose, altruistic,
   mid-power group: sustained in about 95% of runs, originating or
   introduced. The replication (finding 13) shows this class of profile is
   robust, but the ranking within it is not: with each seed, 10 to 12
   profiles reach 94% or more (the best 95.5 to 96.5%), all of them loose and
   mid-power, and their order changes from seed to seed. Over 2,000 steps
   instead of 500, middling groups do as well as loose ones (finding 27).

### What the seed group's attributes do, and through which mechanism

4. **Tight groups are poor starting points, because of conformity.** Sustained
   share by the seed group's tightness, low / mid / high: 45% / 30% / 1%.
   Without conformity: 38% / 42% / 32%. Without caution (less
   experimentation) or sanctions, the effect barely changes (−0.41, −0.40
   instead of −0.44). A rare new practice in a conformist group is pulled back
   to the majority before it can prove itself.
5. **Sanctions hold the finish.** With every group seeded under severe stress
   the commons is sustained in 96% of runs; without sanctions, in 9%. The norm
   enforcement that does not matter for a start protects a practice once it is
   the majority.
6. **Power works through the water, not prestige.** Sustained share by the
   seed group's power: 0% / 46% / 29%. Without prestige: unchanged (and the
   cell-by-cell differences are no larger than sampling noise). With equal
   shares in a shortage: 41% / 46% / 47%, and single-seed success rises from
   25% to 45%. When powerful groups get more water, a weak group's members
   look worse off and nobody copies them, while a powerful group is shielded
   from the shortage that would make the practice pay.
7. **Parochialism matters only for outsiders' practices, through ownership.**
   It lowers success when the practice is introduced (−0.14 from low to high)
   but not when it originates in the group (0.00). Without the ownership
   mechanism the effect nearly vanishes (−0.04) and introduction succeeds about
   twice as often (49% vs 25%).

### The other groups

8. **The neighbours matter more than the pioneer.** Single-seed success by the
   other four groups' character: loose 41%, middling 25%, more powerful 15%,
   poorer 4%, less altruistic 0%, tight 0%. With tight neighbours even seeding
   every group fails (0%); with poorer or less altruistic neighbours it
   succeeds about half the time (56%, 52%).
9. **Power is relative.** With more powerful neighbours only an equally
   powerful seed group ever succeeds (seed power low / mid / high:
   0% / 0% / 46%).
10. **All five background attributes low: nothing is sustained, but not because
    nothing spreads.** Adoption stalls short of the threshold (adoption gap
    −0.27, against −0.43 in the middling background).

### New in October 2026: cross-checks

11. **More powerful neighbours block a weaker pioneer through the water
    shares.** With equal shares in a shortage, single-seed success with
    powerful neighbours rises from 15% to 40% (originate) and 39%
    (introduce), and the effect of the seed group's own power falls from
    +0.46 to +0.12 (low / mid / high: 0% / 0% / 46% → 34% / 41% / 46%). The
    mechanism behind finding 9 is the one behind finding 6. Once power stops
    deciding who can start, tightness decides instead: its effect grows from
    −0.26 to −0.70 (loose pioneers 72%, tight 2%).
12. **Tight neighbours block the practice through conformity.** Without
    conformity, a tight background goes from 0% everywhere to 88% with every
    group seeded and 44% / 57% for single seeds (originate / introduce).
    Single seeds then do a little better than in the middling background
    without conformity (37%, 49%), though seeding every group does worse
    (88% against 97%). The mechanism behind finding 8's worst case is the one
    behind finding 4. Two things are new in this background: introducing the
    practice beats originating it by 12 to 14 points at every level of
    parochialism (explained by the support that comes with introduction,
    finding 20), and seeding at scarcity matters much more than elsewhere
    (+0.23 with every group seeded, +0.25 for origination).

### New in October 2026: replication

13. **The effects are not Monte Carlo noise.** Rerunning the severe-stress E1
    with seeds 2 and 3 reproduces every headline number: the references
    (0% / 96% / 25% / 25%) and the adoption gap (−0.43) exactly, and every
    attribute effect to within 0.01. Cell by cell, the sustained shares
    correlate at 0.993, and their mean absolute difference (0.020 and 0.021)
    is what sampling 50 runs per cell predicts (0.020). Individual cells can
    differ by up to 30 to 36 points, as expected for a few cells out of 1,952
    with 50 runs each: read cells as estimates with a ±14-point 95% interval,
    and averages over many cells as precise.

### New in October 2026: scenarios

14. **In the example scenario (Highland, Valley, Riverside) nothing is
    sustained, because two of the three groups refuse.** Valley, loose and
    altruistic, adopts whenever the practice reaches it (0.61 to 0.99).
    Highland, large, tight and powerful, does not (0.01 to 0.03) even when
    seeded: under rationing it barely feels the shortage, and its conformity
    pulls the practice back. Riverside, poor and less altruistic, does not
    either (0.02 to 0.04), and a seed there spreads nowhere. Overall adoption
    is at most 0.33 against the 0.75 needed.
15. **Four extreme groups: the tight groups decide the outcome.** With
    Dominant (tight, parochial, rich, very powerful), Marginal (loose, open,
    poor, weak), Open (loose, open, very altruistic) and Closed (tight,
    parochial, very altruistic), nothing is sustained in any seeding. The two
    tight groups never adopt; the two loose ones do when the practice starts
    in Open (Marginal 0.66 to 0.83, Open 0.95 to 0.99). Two of four equal
    groups adopting gives 0.5 at most, below the 0.75 needed: no choice of
    starting point can fix that.
16. **Equal shares let the weakest group pass the practice on, but do not
    reach the tight groups.** Without power-weighted shares, a seed in
    Marginal spreads to Open (from 0.02 to 0.97 when introduced), and the
    payoff inequality between groups falls from a Gini of 0.18 to 0.03; the
    tight groups still stay at 0, so nothing is sustained.
17. **Without conformity the commons can be sustained, and only by starting in
    the closed group.** Seeding every group or seeding Closed (originating or
    introduced) at scarcity sustains the commons in 100% of runs. Seeding
    Dominant or Open at scarcity reaches every group except Closed and fails
    (0 to 8%). During plenty only Closed works at all (introduced 86%,
    originating 22%; every group seeded 4%).
    Closed adopts a practice that starts with it, and the others copy it, but
    its parochial filter keeps it from copying anyone else (confirmed by
    finding 21).
18. **Where nothing holds a majority in place, adoption falls back to where
    saving stops paying.** In finding 17 adoption ends at 0.74 to 0.77
    against an A* of 0.75: once enough groups save water the shortage
    disappears, saving stops paying, and the group with the least to gain and
    the least norm pressure (Marginal: loose and poor) drops it. Whether the
    commons counts as "sustained" then depends on a few hundredths of
    adoption; the store drains, if at all, very slowly (finding 22). E1 shows the
    same force at full scale: with every
    group seeded, mean adoption ends at 0.92 with sanctions, still 0.96
    without conformity, but 0.52 without sanctions (finding 5). Read scenario
    outcomes with the adoption in each group and the adoption gap, not only
    the sustained share.

### New in October 2026, second round: calibration

19. **The conclusions survive the calibration; the success rates do not.**
    Moving each calibrated learning parameter of amendment A3 down and up
    (25 runs per cell, severe stress) changes how often a single seed
    succeeds, from 8% to 40%: the conformity exponent θ (1.2: 37 to 40%;
    2: 8 to 9%) and the value of saved water λ₀ (2: 8%; 8: 37 to 38%) matter
    most, the payoff-learning slope β_s little (5: 19%; 20: 27%; default
    25%). Every qualitative result holds in all six:
    - tightness hurts (sustained share by tightness always falls from low to
      high; effect −0.16 to −0.69), and the best starting groups are always
      loose and never weak;
    - a weak seed group almost never succeeds (0 to 2%), with one exception:
      when saved water is valued highly (λ₀ = 8) it succeeds 12 to 15% of
      the time; a mid-power group always does better than a powerful one;
    - parochialism matters only for an introduced practice (−0.04 to −0.20,
      against −0.01 to +0.02 for origination);
    - seeding at scarcity always beats seeding during plenty (+0.03 to
      +0.12 for single seeds);
    - seeding every group always does far better than any single seed (77 to
      100%).
    Where success is rare (θ = 2, λ₀ = 2) the effects are smaller in
    percentage points, but their signs and order are the same. Individual
    cells change much more than sampling explains (mean differences 0.04 to
    0.17), so the calibration decides *which* cells succeed, while the
    patterns across cells stay. The sensitivity runs used severe stress only.

### New in October 2026, second round: the open questions

20. **Introduction beats origination with tight neighbours because of the
    support that comes with it.** Without the subsidy and outside
    demonstrators (`--no-support`), introduction falls from 57% to 44%,
    exactly the origination rate, and cell by cell the two modes become
    indistinguishable (mean difference 0.024, the size of sampling noise).
    Support also halved the penalty for a tight seed group (tightness effect
    on introduction −0.10 with support, −0.22 without, as for origination)
    and lifted a mid-power seed from 70% to 95%. In the middling background
    the two modes tie on average (25% each), consistent with support being
    offset there by the ownership penalty that parochial groups attach to an
    outsider's practice (finding 7).
21. **The parochial filter is what keeps the closed group out.** In the
    extreme scenario without conformity, switching the filter off too lets
    Closed adopt from any starting point: at scarcity every seeding except
    Marginal's sustains the commons in 100% of runs (Marginal, too weak to
    be copied under power-weighted shares, still fails). During plenty an
    introduced practice still does better than an originated one (Closed:
    100% against 8%), again the support carrying the practice until it pays.
22. **Without conformity, adoption settles just below the threshold, at any
    level of stress.** In the extreme scenario without conformity:
    - at ρ = 0.75 the commons needs only 0.625, yet adoption stops at 0.56
      to 0.58: Dominant and Open adopt, Marginal stays at 0.24 and Closed out,
      with a 3% shortage left; seeding Closed brings Closed in but Open drops
      to 0.32. Nothing is sustained apart from Closed seeded (14% at
      scarcity, 70% introduced during plenty). The expected outcome
      (three adopting groups clear the lower threshold) did not happen:
      with less stress there is less to gain from saving, so adoption stops
      lower;
    - at ρ = 0.65 (A* = 0.875) adoption reaches 0.82 at best, with Marginal
      at 0.28 and a 4% shortage, and nothing is sustained;
    - at 1,500 steps instead of 500 (ρ = 0.7) the outcomes are the same
      (every group seeded at scarcity 100% → 92%; everything else
      unchanged). Where a small shortage is present it persists rather than
      growing. Where there is none but adoption is just under A*, the
      deficit is below 1% of the recharge, too small for 1,500 steps to tell
      a very slow drain from a steady state (3,000 steps at ρ = 0.75 show it
      is a drain, finding 26).
    Payoff-driven learning stops where saving just pays for itself, which
    leaves a small chronic shortage (consistent with the shortage-equals-cost
    equilibrium of verification check V5). Crossing the threshold needs something that
    holds adoption above what pays privately: in E1, the sanctions of tight
    groups (finding 5).

### New in October 2026, third round: follow-ups

23. **Mild stress became winnable when saved water was valued highly, not
    when conformity was weakened.**
    Under mild stress (ρ = 0.85) no single seed succeeds at the default
    calibration (0%). Weakening conformity (θ = 1.2) does not change that
    (0%; the best profile 4%), though seeding every group improves (34% →
    55%). Raising the value of saved water (λ₀ = 8) does: single seeds 34%
    (originate) and 40% (introduce), every group 89% (78% during plenty, 100%
    at scarcity). Under mild stress the barrier is that saving is worth too
    little, not that conformity is too strong. Once it is winnable, the same
    patterns appear as under severe stress: tightness hurts (−0.50 / −0.58),
    altruism helps (+0.41), parochialism matters only on introduction (−0.11
    against +0.01), scarcity beats plenty (+0.09 to +0.22), and a weak seed
    group does worst (13 to 17%, against 43 to 51% for mid or high power).
24. **The conformity exponent acts only through conformity.** With conformity
    switched off, θ = 2 and θ = 1.5 give the same results (single seeds 37% /
    49% in both; cells differ by 0.027 on average, the size of sampling noise
    for 25 against 50 runs). A consistency check of the model: θ has no other
    route into it.
25. **With strong conformity, equal water shares barely help.** At θ = 2,
    sharing shortages equally raises single-seed success only from 8–9% to
    12–13% (at the default: 25% to 45%), and the effect of the seed group's
    power does not shrink (+0.11 → +0.15); a weak seed group goes from 0% to
    4–5%. Switching conformity off, by contrast, lifts single seeds to 37% /
    49%. So the expected result ("the power effect shrinks with equal
    shares, as at the default") did not hold at θ = 2: when conformity stops
    almost every start, the water-share barrier has little left to block.
    Which barrier binds depends on the calibration; that each one is real
    does not (finding 19).
26. **Near the threshold, 500 steps is not long enough.** In the extreme
    scenario at ρ = 0.75 without conformity, running 3,000 steps instead of
    500 leaves every seeding with a lasting shortage unchanged (adoption
    0.56, shortage 3%), but moves the two cells that ended near A* = 0.625,
    from opposite sides, toward the same state. Seeding Closed at scarcity:
    sustained 14% → 64% (median adoption 0.57 → 0.66; Open's adoption rises
    from 0.27 to 0.59, presumably as the store slowly drains and saving
    starts to pay).
    Introducing into Closed during plenty: 70% → 30% (median 0.75 → 0.59;
    Open falls from 0.97 to 0.33). Payoff learning pulls adoption to the
    threshold from both sides (finding 22), and a sustained share measured
    near it after 500 steps is provisional.

### New in October 2026, fourth round: horizon and mild-stress mechanisms

27. **A longer horizon keeps every conclusion but narrows the tightness
    effect, and moves the best starting point.** Running the severe-stress E1
    for 2,000 steps instead of 500 (25 runs per cell) leaves the references
    almost unchanged (every group 98%; single seeds 26% originate, 31%
    introduce, against 25% / 25%) and every sign the same. Two things move:
    - the tightness effect shrinks from −0.44 to −0.26 (originate) and
      −0.46 to −0.27 (introduce). Tight seed groups gain (1% → 9 to 12%):
      the seed group itself still never adopts, but given time its
      neighbours pick the practice up (other groups' adoption 0.10 → 0.16).
      Loose seed groups lose (46% → 37%): their adoption stays the same on
      average (0.53 → 0.52) but sits near the threshold, so more runs end
      just below it (finding 22);
    - the best starting groups are now middling in tightness (0.5) rather
      than loose (0.1): at mid power, loose and middling seeds do equally
      well (57% and 56%, against 79% and 57% at 500 steps). A little
      tightness, and so a little sanctioning, helps to hold a practice once
      it has spread (finding 5).
    Introduction now does somewhat better than origination (31% against 26%)
    and the parochialism penalty on introduction is smaller (−0.06 against
    −0.14). Power still works as before (seed power low / mid / high: 0 / 41
    / 36% originating). The severe-stress conclusions of findings 2 and 4 to 7
    stand; the best starting group of finding 3 depends on how long one
    waits.
28. **Under mild stress the same two mechanisms are at work.** With saved
    water valued highly (λ₀ = 8), where mild stress is winnable (finding 23):
    - equal water shares remove the effect of the seed group's power
      completely (+0.34 → 0.00; low / mid / high 13 / 43 / 47% → 42 / 43 /
      43%) and raise single-seed success from 34 / 40% to 43 / 50%;
    - without conformity the tightness effect almost disappears (−0.50 →
      −0.17 originating, −0.58 → −0.12 introduced), single seeds rise to
      38 / 50%, and the parochialism penalty on introduction vanishes too
      (−0.11 → −0.02), as with tight neighbours (finding 12). Seeding every
      group does a little worse without conformity (89% → 82%).
    Power acts through the water and tightness through conformity under
    mild stress as under severe stress (findings 4 and 6).

### New in November 2026: identifiability (0.2.3)

From `miras commons identify`, 12,000 simulated studies each: the example
scenario from three starting points (findings 29 to 31), then bigger surveys,
more waves and the extreme groups (32 and 33). Details:
`commons-identifiability.md`.

29. **Unequal water shares can be measured; use water-delivery records.** One
    survey of adoption recovers about half of the information about the power
    weighting of water shares (contraction 0.46 to 0.59); adding each group's
    shortfall from delivery records recovers nearly all of it (0.87 to 0.99).
30. **Conformity is hard to measure and needs repeated surveys.** One survey
    recovers about a quarter of the information about the conformity exponent
    when the practice starts in one group (0.23 to 0.25), five survey waves
    0.38 to 0.44, and waves plus water records about one half (0.49 to 0.51).
    Seeding every group helps (up to 0.62). No design confuses the two
    mechanisms along a trade-off (no equifinality); conformity's trace is
    simply faint.
31. **Strong unequal shares hide conformity in the data.** With a survey and
    water records, the conformity exponent is not identified wherever the
    power weighting exceeds about 0.7: when shortages fall on the weak
    groups, adoption stalls there whatever the conformity. One barrier masks
    the other in the data as in the outcomes (finding 25).

32. **More survey waves help; more respondents barely do.** For a practice
    introduced into Valley, four times as many respondents (400 per group)
    added only 0.01 to 0.03 to the contraction of the conformity exponent,
    while ten waves instead of five added 0.07 to 0.11 (best design: 0.58).
    The limit is the model's own randomness, not sampling; what informs
    about conformity is how adoption changes over time.
33. **Where conformity is decisive, its strength cannot be measured.** With
    the extreme groups, where conformity decides the outcome, the
    conformity exponent is the least identifiable of all runs (one survey
    0.13, not identified anywhere; five waves with records 0.35), while
    water shares are well identified even from one survey (0.79). In very
    tight groups a minority practice disappears for any exponent in the
    prior range, so data can show that conformity blocks the practice but
    not how strong it is.

### New in November 2026: how runs end in E1

34. **Most single-seed successes at 500 steps are still changing.** The
    severe-stress E1 rerun with the 0.2.3 outcomes (25 runs per cell)
    reproduces the October numbers, and shows how its runs end. With every
    group seeded, 98% are sustained and 94% have settled. With a single seed,
    only 66% of runs have settled, and of the 25% that are sustained only
    about a third (8 points of the 25) have; of the unsettled runs 83% are
    still rising, typically right at the threshold (median adoption gap
    0.00). Settled runs are mostly the clear failures (58 of the 75% that
    are not sustained): weak seed groups (96% settled) and tight ones (84%).
    Runs that end with a low shortage but not sustained are rare in E1
    (27% low shortage against 25% sustained), unlike the extreme scenario
    (finding 22). So the single-seed percentages of findings 1 to 9 are
    provisional in size, though not in sign: the 2,000-step E1 kept every
    sign and moved the sizes (finding 27).

### New in December 2026 (0.2.4): network identifiability, scenario horizons and variants

35. **Network questions recover conformity—even where adoption surveys
    cannot.** Recording per-group learning events (`CommonsResult.events`)
    and observing the share of social adopters naming an in-group source plus
    the share of social switchers moving toward their group's majority lifts
    conformity contraction in `examples/extremes.json` (5 waves) from 0.35
    (`panel+water`) to **0.74** (`panel+network` and `panel+water+network`),
    removing every `NOT_IDENTIFIED` finding. In the example scenario (5
    waves), `panel+water+network` raises θ contraction to **0.82** (Valley),
    **0.73** (Highland), and **0.84** (every group), while keeping γ at
    0.97–0.98 and 90% coverage at 0.81–0.93; even a single endline `network`
    survey on Valley (0.61) outperforms ten waves of `panel+water` (0.58).
    Ten waves of network data push ABC to 90–160 columns, where 90% coverage
    drops to 0.71–0.80 at 12,000 simulations—making five-wave
    `panel+water+network` the well-calibrated design (`commons-identifiability.md`,
    `commons-results-v024.md`).
36. **Two thousand steps settles almost every scenario cell.** Comparing 500
    steps against 2,000 steps on `examples/extremes.json` raises settled runs
    from 12–58% (for `all`, `Open originate`, `Dominant originate` and
    `Closed originate`) to **96–100%** across all 20 cells in about a minute
    on 8 cores, while Marginal adoption climbs as slow trajectories finish
    (e.g. `Dominant originate` scarcity 0.48 → 0.61, `all` plenty 0.74 →
    0.85). On `examples/commons_scenario.json`, 98–100% of runs settle in 75
    seconds. Accordingly, 2,000 steps is now the default for
    `miras commons scenario` while E1 stays 500.
37. **Active rejection of owned traits (D4c) blocks single-seed diffusion
    entirely.** Turning on `--on ownership_rejection` in severe-stress E1
    (25 runs per cell) drops single-seed sustainability from **25% / 25%**
    (originate / introduce) to **0% / 0%** and the best single profile from
    **100% to 0%** (adoption gap −0.43 → −0.69; 99% settled), because
    carrying another group's or outsiders' trait imposes a continuing utility
    penalty on parochial neighbours. Unowned every-group seeding is
    unaffected (98% sustained).
38. **Targeted elite first adopters (D3b) help when starting in a tight,
    powerful group.** With `--on within_group_status`, seeding the highest-status
    members (`--target elite`) outperforms peripheral seeding
    (`--target peripheral`) whenever starting in Highland in the example
    scenario (scarcity Valley adoption 0.99 vs 0.81 originate and 0.99 vs
    0.71 introduce; plenty Valley adoption 0.77 vs 0.69 and 0.71 vs 0.55),
    and produces the first sustained runs (2% on Highland originate during
    plenty) observed in that scenario.
39. **Power imposition (D8) pushes adoption downward to weaker groups, not
    upward to powerful holdouts.** With `--on power_imposition` in the
    example scenario, adopting Valley (power 1.0) compels weaker Riverside
    (power 0.5) from 0.03 up to **0.73–0.92**, lifting overall adoption from
    0.32–0.33 to **0.47–0.53** and cutting shortage from 0.20 to 0.11–0.14.
    Neither scenario becomes sustained, however, because the tightest
    holdouts (Highland at power 2.0, Dominant at power 3.0) are stronger than
    the adopters and cannot be compelled.

## What this says, in one paragraph

Within this model, where to start matters less than who will refuse. A
resource-saving practice spreads from a loose group and fails in a tight one.
It reaches the other groups only if their members can see it pay, which
power-weighted water shares prevent for a weak pioneer and spare a powerful
group from. Left to what pays privately, adoption stops just short of what
the commons needs, with a small shortage left over; it is held
above the threshold by sanctions, part of the same tightness whose conformity
blocks it at the start. When some groups are tight and closed, no starting
point is enough while their conformity holds; if it weakens, the practice
has to start inside the closed group, whose parochial filter otherwise keeps
it out. Outside support (a subsidy and demonstrators) helps an introduced
practice through the period before it pays. Sharing shortages equally helped
in every run set where it was tried, though little when conformity is
strong. Under mild stress a single start worked only in the run where saved
water was valued highly. These conclusions held under every calibration
tried; the success rates, which barrier binds, and (with a longer horizon)
which starting group is best did not.

## Caveats

- The calibration (A3) changes the success rates a great deal (single seeds
  8 to 40% under severe stress, 0 to 40% under mild stress) but not the
  conclusions (findings 19 and 23). The sensitivity runs moved one parameter
  at a time; under mild stress only θ = 1.2 and λ₀ = 8 were tried.
- Most runs use 500 steps. A 2,000-step E1 keeps every conclusion but
  shrinks the tightness effect and favours a middling rather than a loose
  starting group (finding 27).
- Five groups of equal size in E1 and E1b; the scenarios vary sizes only in
  the example file.
- "Sustained" is strict: a run that ends just below A* with a 1 to 4%
  shortage counts as not sustained (finding 22), and near the threshold the
  outcome after 500 steps can still change (finding 26). Read it with the
  adoption gap, the shortage and the adoption in each group.
- Findings 21, 22 and 26 come from one invented four-group scenario; they show
  what the model can do, not how common it is.
- E1 runs default to 500 steps, where a third of single-seed runs have not
  settled (finding 34); their outcomes are provisional in size. Scenarios
  default to 2,000 steps from 0.2.4, where 96–100% of runs settle (finding 36).
- The model is a tool for thinking about mechanisms and study design, not a
  forecast for any real basin. Applying it to real communities would need
  descriptions of those communities from the people who know them, which
  this project does not have.
