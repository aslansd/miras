# miras.commons identifiability

Groups: Highland, Valley, Riverside. Seeding: introduce (group Valley) during scarcity. 500 steps; surveys of 100 people per group at steps 100, 200, 300, 400, 500.

Contraction: how much the data narrow the prior (0 = not at all, 1 = fully), averaged over test datasets. Coverage: how often the 90% interval contains the truth (should be near 0.90).

| design | theta contraction | gamma_share contraction | lambda0 contraction | findings |
| --- | --- | --- | --- | --- |
| survey | 0.25 | 0.53 | 0.30 | NOT_IDENTIFIED (theta); NOT_IDENTIFIED (lambda0) |
| survey+water | 0.32 | 0.96 | 0.52 | NOT_IDENTIFIED (theta) |
| panel | 0.38 | 0.66 | 0.41 | NOT_IDENTIFIED (lambda0) |
| panel+water | 0.51 | 0.98 | 0.61 | none |
| network | 0.61 | 0.65 | 0.41 | NOT_IDENTIFIED (lambda0) |
| panel+network | 0.80 | 0.72 | 0.49 | none |
| panel+water+network | 0.82 | 0.98 | 0.69 | none |

| design | theta coverage | gamma_share coverage | lambda0 coverage |
| --- | --- | --- | --- |
| survey | 0.90 | 0.92 | 0.93 |
| survey+water | 0.88 | 0.91 | 0.92 |
| panel | 0.91 | 0.88 | 0.95 |
| panel+water | 0.92 | 0.87 | 0.92 |
| network | 0.94 | 0.96 | 0.92 |
| panel+network | 0.84 | 0.89 | 0.94 |
| panel+water+network | 0.82 | 0.86 | 0.89 |

## survey: one survey at the end: adoption in each group

3 observed numbers.

- **NOT_IDENTIFIED** (warning) `theta` *where theta > 2.38*: The posterior for theta is close to its prior (contraction 0.14 in this region): these summaries carry little information about it, alone or in combination with other parameters.
- **NOT_IDENTIFIED** (warning) `lambda0` *where gamma_share < 0.703*: The posterior for lambda0 is close to its prior (contraction 0.14 in this region): these summaries carry little information about it, alone or in combination with other parameters.

## survey+water: the survey plus each group's water shortfall (records)

6 observed numbers.

- **NOT_IDENTIFIED** (warning) `theta` *where gamma_share > 0.703*: The posterior for theta is close to its prior (contraction 0.16 in this region): these summaries carry little information about it, alone or in combination with other parameters.

## panel: the survey repeated at several waves

15 observed numbers.

- **NOT_IDENTIFIED** (warning) `lambda0` *where gamma_share < 0.703*: The posterior for lambda0 is close to its prior (contraction 0.14 in this region): these summaries carry little information about it, alone or in combination with other parameters.

## panel+water: the panel plus each group's water shortfall before each wave

30 observed numbers.

No findings.

## network: the endline survey plus network questions (in-group source and majority-switch shares)

9 observed numbers.

- **NOT_IDENTIFIED** (warning) `lambda0` *where gamma_share < 0.703*: The posterior for lambda0 is close to its prior (contraction 0.15 in this region): these summaries carry little information about it, alone or in combination with other parameters.

## panel+network: the panel plus network questions for each wave

45 observed numbers.

No findings.

## panel+water+network: the panel plus water shortfall records and network questions for each wave

60 observed numbers.

No findings.

