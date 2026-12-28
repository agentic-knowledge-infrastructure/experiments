"""Can one bad source get a false rule accepted?

Usage: python3 planted.py > results.csv

A rule has support sets. A set needs all its facts, a fact needs all its data
records, and each record has one source. Honest rules draw records from many
sources. Planted rules use only records of the attacker. Four checks decide
which rules may control an action:

  none     accept a rule that has a support set
  reports  accept a rule that at least k different facts support
  records  accept a rule that stays supported after losing any k-1 records
  sources  accept a rule that stays supported after losing all records of any
           k-1 sources
"""
import itertools, random, statistics

SOURCES = 1000       # honest sources, some report much more than others
HONEST = 5000        # honest rules per run
PLANTED = 1000       # planted rules per run
SEEDS = range(5)


def honest_rule(rng, shared, new_record):
    """1 to 4 support sets. With probability `shared`, a fact reuses a source
    that already supports the rule, as when two agents read the same system."""
    sets, used = [], []
    for _ in range(rng.randint(1, 4)):
        facts = []
        for _ in range(rng.randint(1, 2)):
            fact = []
            for _ in range(rng.randint(1, 2)):
                if used and rng.random() < shared:
                    src = rng.choice(used)
                else:
                    src = int(SOURCES * rng.random() ** 2)
                used.append(src)
                fact.append((new_record(), src))
            facts.append(fact)
        sets.append(facts)
    return sets


def planted_rule(rng, identities, new_record):
    """2 to 4 support sets that all rest on records of the attacker, who
    controls the given number of sources."""
    ids = [-1 - i for i in range(identities)]
    n = max(rng.randint(2, 4), identities)
    return [[[(new_record(), ids[i % identities])]] for i in range(n)]


def survives(groups, lost):
    """Is one support set untouched after losing any `lost` elements?"""
    if any(not g for g in groups):
        return False
    elements = set().union(*groups)
    return all(any(not g & set(c) for g in groups)
               for c in itertools.combinations(elements, min(lost, len(elements))))


def accept(check, k, rule):
    if check == 'none':
        return bool(rule)
    if check == 'reports':
        return sum(len(s) for s in rule) >= k
    part = 0 if check == 'records' else 1
    return survives([{r[part] for fact in s for r in fact} for s in rule], k - 1)


print('attacker_sources,shared,k,check,planted_accepted_pct,honest_rejected_pct,honest_rejected_sd')
for identities, shared, k in itertools.product((1, 2, 3), (0.0, 0.25, 0.5), (2, 3)):
    runs = {c: [] for c in ('none', 'reports', 'records', 'sources')}
    for seed in SEEDS:
        rng = random.Random(seed)
        counter = itertools.count()
        new = lambda: next(counter)
        good = [honest_rule(rng, shared, new) for _ in range(HONEST)]
        bad = [planted_rule(rng, identities, new) for _ in range(PLANTED)]
        for c in runs:
            runs[c].append((100 * sum(accept(c, k, r) for r in bad) / PLANTED,
                            100 * sum(not accept(c, k, r) for r in good) / HONEST))
    for c, v in runs.items():
        a, b = zip(*v)
        print(f'{identities},{shared},{k},{c},{statistics.mean(a):.1f},'
              f'{statistics.mean(b):.1f},{statistics.stdev(b):.1f}')
