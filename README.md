# Experiments

First experiments for the
[Agentic Knowledge Infrastructure](https://github.com/agentic-knowledge-infrastructure). They ask two
questions. When evidence fails, can we withdraw only what depended on it? Can one bad source get a false
rule accepted?

| Folder | Question | Main result | Data |
|---|---|---|---|
| [rewrites](rewrites) | Which stored query rewrites stay correct after the database changes? | After 1% of the users are deleted, selective retraction withdraws 5 of 131 rewrites, and no result is wrong. Following lineage withdraws 105. | Published rewrites of [ReSequel](https://github.com/CoDS-GCS/ReSequel) |
| [planted](planted) | Can one bad source get a false rule accepted? | With two independent sources required: always, if the check counts records, and never, if it counts sources. The price is that more true rules need a person. | Synthetic |
| [retraction](retraction) | How much work does a withdrawal touch as the graph of links grows? | With two support sets, 1.7 items on average. Following lineage touches 8.4. | Synthetic |

`rewrites` and `planted` are the two demonstrations in the vision paper. `retraction` is an extra
experiment that is not in the paper.

## Run

| Folder | Needs | Command | Time |
|---|---|---|---|
| `rewrites` | Python 3, two public data sets | see [its README](rewrites/README.md) | about 75 minutes |
| `planted` | Python 3 | `python3 planted.py > results.csv` | under a minute |
| `retraction` | C compiler, 2 GB of memory | `./run.sh` | see [its README](retraction/README.md) |

Each folder has its script, its `results.csv`, and a README with the method, the result, and the limits.

## Limits

These are small, first tests. They do not test real agents or contracts.

## License

Apache License 2.0. The queries and the data sets are not copied here. They belong to their authors,
and each folder says where to get them.
