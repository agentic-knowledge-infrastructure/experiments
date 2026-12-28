"""Which stored query rewrites stay correct after the data changes?

Usage: python3 rewrites.py RESEQUEL_DIR CARDEST_DIR [--runs N] [--changes C ...]

A rewrite that avoids a join is correct only while each row still finds its
partner in the avoided table. The script derives this condition from the text of
the query and its rewrite, changes the data, and compares four policies.
"""
import argparse, collections, os, re, statistics, time
import duckdb, sqlglot
from sqlglot import exp

ap = argparse.ArgumentParser()
ap.add_argument('resequel')
ap.add_argument('cardest')
ap.add_argument('--runs', type=int, default=3)
ap.add_argument('--changes', nargs='+',
                default=['none', 'unreferenced_users', 'users', 'posts'])
args = ap.parse_args()

WORK = os.path.join(args.resequel, 'Experiments/workload/PostgreSQL')
DATA = os.path.join(args.cardest, 'datasets', 'stats_simplified')
ORIG, REWR = (os.path.join(WORK, d) for d in ('stats_ceb', 'stats_ceb-gemini-2.5-pro-select'))
TABLES = ['users', 'posts', 'postLinks', 'postHistory', 'comments', 'votes', 'badges', 'tags']
SKIP = {'query107.sql'}  # the original query runs out of memory

# Every column that names a user, for the control.
USER_REFS = [('comments', 'userid'), ('posts', 'owneruserid'), ('posts', 'lasteditoruserid'),
             ('posthistory', 'userid'), ('votes', 'userid'), ('badges', 'userid')]
NO_REF = ' and '.join(f'not exists (select 1 from {t} x where x.{c} = u.id)' for t, c in USER_REFS)
CHANGES = {
    'none': None,
    # control: 403 users that no row names, so no condition breaks
    'unreferenced_users': f'delete from users where id in (select id from users u where {NO_REF} '
                          'order by hash(id) limit 403)',
    # 1% of the table
    'users': 'delete from users where id in (select id from users order by hash(id) limit 403)',
    'posts': 'delete from posts where id in (select id from posts order by hash(id) limit 920)'}


def text(folder, name):
    with open(os.path.join(folder, name)) as f:
        return f.read()


def norm(sql):
    return ' '.join(sql.lower().replace(';', '').split())


def tables(sql):
    tree = sqlglot.parse_one(sql, read='postgres')
    return collections.Counter(t.name.lower() for t in tree.find_all(exp.Table))


def conditions(sql, avoided):
    """Conditions (table, column, avoided table): each non-null value of the
    column must exist as an id in the avoided table."""
    tree = sqlglot.parse_one(sql, read='postgres')
    name = {(t.alias or t.name).lower(): t.name.lower() for t in tree.find_all(exp.Table)}
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            x = parent[x]
        return x

    for eq in tree.find_all(exp.EQ):  # columns that the joins make equal
        if isinstance(eq.left, exp.Column) and isinstance(eq.right, exp.Column):
            a, b = ((c.table.lower(), c.name.lower()) for c in (eq.left, eq.right))
            parent[find(a)] = find(b)
    cols = list(parent)
    return {(name[y[0]], y[1], name[x[0]]) for x in cols for y in cols
            if name.get(x[0]) in avoided and x[1] == 'id'
            and name.get(y[0]) not in avoided and find(x) == find(y)}


def load():
    con = duckdb.connect()
    schema = re.sub(r'--.*', '', text(ORIG, 'schema.sql')).replace('SERIAL', 'INTEGER')
    for stmt in filter(str.strip, schema.split(';')):
        con.execute(stmt)
    for t in TABLES:
        con.execute(f"copy {t} from '{DATA}/{t}.csv' (header, nullstr '')")
    con.execute('set threads=2; set preserve_insertion_order=false')
    return con


def run(con, sql):
    start = time.time()
    return con.execute(sql).fetchall(), time.time() - start


def broken(con, cond):
    table, col, target = cond
    return con.execute(f'select count(*) from {table} x where x.{col} is not null and not exists '
                       f'(select 1 from {target} y where y.id = x.{col})').fetchone()[0] > 0


rules = [f for f in sorted(os.listdir(REWR)) if f.endswith('.sql') and f not in SKIP
         and norm(text(ORIG, f)) != norm(text(REWR, f))]
reads = {f: tables(text(ORIG, f)) for f in rules}
support = {}
for f in rules:
    avoided = set(reads[f] - tables(text(REWR, f)))
    support[f] = conditions(text(ORIG, f), avoided) if avoided else set()
    assert bool(avoided) == bool(support[f]), f
print(f'# {len(rules)} rewrites, {sum(map(bool, support.values()))} avoid a join')

print('change,policy,withdrawn,wrong_results,max_error_pct,seconds,check_seconds')
for change in args.changes:
    con = load()
    if CHANGES[change]:
        con.execute(CHANGES[change])
    start = time.time()
    failed = {c for c in set().union(*support.values()) if broken(con, c)}
    check = time.time() - start
    results = [{f: (run(con, text(ORIG, f)), run(con, text(REWR, f))) for f in rules}
               for _ in range(args.runs)]
    changed = {'unreferenced_users': 'users'}.get(change, change)
    policies = {
        'keep': set(),
        'selective': {f for f in rules if support[f] & failed},
        'lineage': {f for f in rules if changed in reads[f]},
        'discard': set(rules)}
    for name, out in policies.items():
        errors = [abs(r[f][1][0][0][0] - r[f][0][0][0][0]) / max(1, r[f][0][0][0][0])
                  for r in results[:1] for f in rules
                  if f not in out and r[f][0][0] != r[f][1][0]]
        secs = statistics.median(sum(r[f][0 if f in out else 1][1] for f in rules) for r in results)
        print(f'{change},{name},{len(out)},{len(errors)},{100 * max(errors, default=0):.2f},'
              f'{secs:.1f},{check if name == "selective" else 0:.2f}', flush=True)
