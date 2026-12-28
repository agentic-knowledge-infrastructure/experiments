# Experiments

First experiments for the
[Agentic Knowledge Infrastructure](https://github.com/agentic-knowledge-infrastructure). They are the
three demonstrations in Section 5.3 of the vision paper. When evidence fails, can we withdraw only what
depended on it? Does work with other support survive? Can one bad source get a false rule accepted?

| Folder | In the paper | Question | Main result | Data |
|---|---|---|---|---|
| [rewrites](rewrites) | Changing Data | Which stored query rewrites stay correct after the database changes? | After 1% of the users are deleted, selective retraction withdraws 5 of 131 rewrites, and no result is wrong. Following lineage withdraws 105. | Published rewrites of [ReSequel](https://github.com/CoDS-GCS/ReSequel) |
| [retraction](retraction) | Other Support | How much work does a withdrawal touch as the graph of links grows? | With two support sets, 1.7 other items on average, from 100,000 to 30 million items. Following lineage touches about 8.5. | Synthetic |
| [planted](planted) | Planted Records | Can one bad source get a false rule accepted? | With two independent sources required: always, if the check counts records, and never, if it counts sources. The price is that more true rules need a person. | Synthetic |

## Run

| Folder | Needs | Command | Time |
|---|---|---|---|
| `rewrites` | Python 3, two public data sets | see [its README](rewrites/README.md) | about 75 minutes |
| `retraction` | C compiler, 2 GB of memory | `./run.sh` | see [its README](retraction/README.md) |
| `planted` | Python 3 | `python3 planted.py > results.csv` | under a minute |

Each folder has its script, its `results.csv`, and a README with the method, the result, and the limits.

## Limits

These are small, first tests. They do not test real agents or contracts.

## License

Apache License 2.0. The queries and the data sets are not copied here. They belong to their authors,
and each folder says where to get them.
