# Planted records

**Question.** Can one bad source get a false rule accepted?

A rule has one or more *support sets*. Each set is enough to justify the rule alone. It rests on data
records, and each record has one source. The program builds 5,000 true rules from 1,000 honest sources.
An attacker adds 1,000 false rules that rest only on the attacker's records. Four checks decide which
rules may control an action:

| Check | It accepts a rule |
|---|---|
| `none` | that has a support set |
| `reports` | that at least *k* different facts support |
| `records` | that stays supported after the loss of any *k*-1 records |
| `sources` | that stays supported after the loss of all records of any *k*-1 sources |

## Run

Needs Python 3 and no packages. It takes less than a minute.

```bash
python3 planted.py > results.csv
```

## Result

One attacker source, *k* = 2, mean of five seeds:

| Check | False rules accepted | True rules rejected |
|---|---|---|
| `none` | 100% | 0% |
| `reports` | 100% | 13% |
| `records` | 100% | 25% |
| `sources` | 0% | 26% to 55% |

The range for `sources` depends on how often the facts of one rule share a source (`shared` from 0 to
0.5). A rejected true rule is not lost. It goes to a person.

An attacker with two sources passes for *k* = 2 and fails for *k* = 3. An attacker with three sources
passes for *k* = 3.

## Columns of `results.csv`

| Column | Meaning |
|---|---|
| `attacker_sources` | sources that the attacker controls |
| `shared` | probability that a record reuses a source that already supports the same rule |
| `k` | independent sources that the check asks for |
| `check` | one of the four checks |
| `planted_accepted_pct` | false rules accepted |
| `honest_rejected_pct`, `honest_rejected_sd` | true rules rejected: mean and standard deviation |

## Limits

The data is synthetic, and no real agents are used. The source of each record is known and correct. That
the `sources` check stops one attacker source follows from its definition. The experiment shows how it
differs from counting records, and what it costs in true rules.
