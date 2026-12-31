# miras.commons identifiability

Groups: Dominant, Marginal, Open, Closed. Seeding: all (group Dominant) during scarcity. 500 steps; surveys of 100 people per group at steps 50, 100, 150, 200, 250, 300, 350, 400, 450, 500.

Contraction: how much the data narrow the prior (0 = not at all, 1 = fully), averaged over test datasets. Coverage: how often the 90% interval contains the truth (should be near 0.90).

| design | theta contraction | gamma_share contraction | lambda0 contraction | findings |
| --- | --- | --- | --- | --- |
| survey | 0.14 | 0.79 | 0.39 | NOT_IDENTIFIED (theta) |
| survey+water | 0.14 | 0.94 | 0.65 | NOT_IDENTIFIED (theta) |
| panel | 0.39 | 0.88 | 0.60 | none |
| panel+water | 0.52 | 0.98 | 0.84 | none |
| network | 0.29 | 0.81 | 0.45 | none |
| panel+network | 0.77 | 0.89 | 0.69 | none |
| panel+water+network | 0.79 | 0.98 | 0.85 | none |

| design | theta coverage | gamma_share coverage | lambda0 coverage |
| --- | --- | --- | --- |
| survey | 0.89 | 0.91 | 0.95 |
| survey+water | 0.89 | 0.88 | 0.91 |
| panel | 0.89 | 0.91 | 0.90 |
| panel+water | 0.89 | 0.82 | 0.84 |
| network | 0.88 | 0.94 | 0.91 |
| panel+network | 0.79 | 0.78 | 0.77 |
| panel+water+network | 0.77 | 0.71 | 0.80 |

## survey: one survey at the end: adoption in each group

4 observed numbers.

- **NOT_IDENTIFIED** (warning) `theta`: The posterior for theta is close to its prior (contraction 0.14): these summaries carry little information about it, alone or in combination with other parameters.

## survey+water: the survey plus each group's water shortfall (records)

8 observed numbers.

- **NOT_IDENTIFIED** (warning) `theta`: The posterior for theta is close to its prior (contraction 0.14): these summaries carry little information about it, alone or in combination with other parameters.

## panel: the survey repeated at several waves

40 observed numbers.

No findings.

## panel+water: the panel plus each group's water shortfall before each wave

80 observed numbers.

No findings.

## network: the endline survey plus network questions (in-group source and majority-switch shares)

12 observed numbers.

No findings.

## panel+network: the panel plus network questions for each wave

120 observed numbers.

No findings.

## panel+water+network: the panel plus water shortfall records and network questions for each wave

160 observed numbers.

No findings.

