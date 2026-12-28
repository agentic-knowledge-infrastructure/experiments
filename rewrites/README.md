# Stored query rewrites after the data changes

**Question.** Which stored query rewrites stay correct after the database changes?

ReSequel publishes query rewrites that a language model proposed and that passed its tests. Some rewrites
avoid a join. This is correct only while each row still finds its partner in the avoided table. The script
derives this condition from the text of the query and its rewrite, and checks it on the data. Then it
compares four policies:

| Policy | It withdraws |
|---|---|
| `keep` | nothing |
| `selective` | the rewrites whose condition is broken |
| `lineage` | the rewrites whose query reads the changed table |
| `discard` | all rewrites |

A withdrawn rewrite is replaced by its original query.

## Data

- Rewrites: [ReSequel](https://github.com/CoDS-GCS/ReSequel), commit `a2b1243a`
- Database: Stats, from [End-to-End-CardEst-Benchmark](https://github.com/Nathaniel-Han/End-to-End-CardEst-Benchmark)

We use the 131 rewrites for Stats-CEB that differ from their query. Nine of them avoid a join. We leave out
`query107`, because its original query runs out of memory.

## Run

```bash
pip install -r requirements.txt
python3 rewrites.py ReSequel End-to-End-CardEst-Benchmark --runs 3 > results.csv
```

It takes about 75 minutes on two cores.

## Result

Rewrites withdrawn, wrong results, and total time of the 131 queries (median of three runs):

| Change | Keep | Selective | Lineage | Discard |
|---|---|---|---|---|
| none | 0, 0 wrong, 20 s | 0, 0 wrong, 20 s | 0, 0 wrong, 20 s | 131, 0 wrong, 349 s |
| 403 users that no row names | 0, 0 wrong, 20 s | 0, 0 wrong, 20 s | 105, 0 wrong, 326 s | 131, 0 wrong, 335 s |
| 403 users (1%) | 0, **5 wrong**, 20 s | 5, 0 wrong, 95 s | 105, 0 wrong, 349 s | 131, 0 wrong, 357 s |
| 920 posts (1%) | 0, **4 wrong**, 19 s | 4, 0 wrong, 25 s | 95, 0 wrong, 295 s | 131, 0 wrong, 321 s |

Checking all conditions takes about 0.1 s.

## Columns of `results.csv`

| Column | Meaning |
|---|---|
| `change` | what is deleted before the queries run |
| `policy` | one of the four policies |
| `withdrawn` | rewrites withdrawn |
| `wrong_results` | rewrites in use that return a wrong count |
| `max_error_pct` | largest relative error among them |
| `seconds` | total time of the workload, median of the runs |
| `check_seconds` | time to check all conditions |

## Limits

The experiment covers one kind of condition, which the text of a rewrite reveals. Each query and its
rewrite run once per run, one after the other. The time of a policy is the sum of the measured times of the
versions that it uses.
