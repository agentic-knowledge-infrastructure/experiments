# Selective retraction on synthetic graphs

**Question.** How much work does a withdrawal touch when the graph of links grows?

Each item above the data level has one or more *support sets*. Each set is enough to justify the item
alone. An item falls when all its sets are broken. Following lineage is the alternative: an item falls
when anything that it came from falls.

The program builds a synthetic graph, withdraws one data item, and compares the two methods. It also
recomputes the whole graph for the first 20 trials, as a check of the result.

## Run

Needs a C compiler and about 2 GB of memory.

```bash
./run.sh
```

This replaces `results.csv`.

## Result

Mean number of items withdrawn for one random data item, in the graph with 30 million items
(mean of three seeds):

| Support sets | Selective | Lineage |
|---|---|---|
| 1 | 4.2 | 4.2 |
| 2 | 1.7 | 8.4 |
| 3 | 1.7 | 14.7 |

With one support set, the two methods are the same. With more sets, selective retraction keeps the items
that have other support. In all runs, the result equals the full recomputation (`mismatches` is 0).

## Columns of `results.csv`

| Column | Meaning |
|---|---|
| `items` | items in the graph |
| `sets` | support sets for each knowledge item and insight |
| `hot` | 0: withdraw a random data item. 100: withdraw one of the 100 most used |
| `seed` | random seed |
| `support_entries` | links in the graph |
| `withdrawn_support`, `withdrawn_lineage` | mean number of items withdrawn by each method |
| `actions_support`, `actions_lineage` | mean number of actions among them |
| `time_mean_us`, `time_p50_us`, `time_p99_us` | time of selective retraction, in microseconds |
| `scan_us` | time to recompute the whole graph, in microseconds |
| `mismatches` | differences from the recomputation |

## Limits

The graph is synthetic, its support sets are assumed to be correct, and it runs in memory on one thread.
