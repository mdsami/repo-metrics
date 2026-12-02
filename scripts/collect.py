#!/usr/bin/env python3
"""Collect branch, contributor, monthly and line-count metrics from a git repo.

Usage:
  python3 collect.py OUTDIR --primary origin/main [--secondary origin/develop]
                     [--repo PATH] [--aliases aliases.json]

Writes OUTDIR/metrics.json. Run `git fetch --all --prune` first.
aliases.json maps author-name variants to one canonical name:
  {"jdoe": "Jane Doe", "JANE DOE": "Jane Doe"}
"""
import argparse, collections, json, re, subprocess

ap = argparse.ArgumentParser()
ap.add_argument('outdir')
ap.add_argument('--primary', required=True, help='main trunk, e.g. origin/main')
ap.add_argument('--secondary', help='optional second long-lived trunk')
ap.add_argument('--repo', default='.')
ap.add_argument('--aliases', help='JSON file: {"name variant": "canonical name"}')
args = ap.parse_args()

def g(*a):
    return subprocess.run(['git', '-C', args.repo, *a], capture_output=True, text=True).stdout

EXCL = re.compile(r'(yarn\.lock|package-lock\.json|pnpm-lock\.yaml|\.min\.(js|css)$|(^|/)dist/|(^|/)build/'
                  r'|\.map$|\.serena/|graphify-out/|\.(png|jpg|jpeg|gif|svg|ico|pdf|woff2?|ttf)$)')
ALIAS = json.load(open(args.aliases)) if args.aliases else {}
TR = [t for t in (args.primary, args.secondary) if t]

def numstat(rng):
    a = d = f = 0
    for line in g('diff', '--numstat', rng).splitlines():
        p = line.split('\t')
        if len(p) < 3 or p[0] == '-' or EXCL.search(p[2]):
            continue
        a += int(p[0]); d += int(p[1]); f += 1
    return a, d, f

def short(ref):
    return ref.split('/', 1)[1] if ref.startswith('origin/') else ref

# Branches: compare each with the trunk it is fewest commits ahead of.
branches = []
for b in g('branch', '-r', '--format=%(refname:short)').split():
    if not b.startswith('origin/') or b == 'origin/HEAD':
        continue
    if b in TR:
        if b == args.secondary:
            ahead = int(g('rev-list', '--count', f'{args.primary}..{b}'))
            a, d, f = numstat(f'{args.primary}...{b}')
            base = short(args.primary)
            first = (g('log', '--reverse', '--format=%cs', f'{args.primary}..{b}').split() or [''])[0]
        else:
            ahead, (a, d, f), base, first = 0, (0, 0, 0), '—', ''
        status = 'trunk'
    else:
        best = min(TR, key=lambda t: int(g('rev-list', '--count', f'{t}..{b}')))
        ahead = int(g('rev-list', '--count', f'{best}..{b}'))
        a, d, f = numstat(f'{best}...{b}') if ahead else (0, 0, 0)
        base = short(best)
        status = 'merged' if ahead == 0 else 'open'
        first = (g('log', '--reverse', '--format=%cs', f'{best}..{b}').split() or [''])[0]
    last, author = g('log', '-1', '--format=%cs|%an', b).strip().split('|', 1)
    branches.append(dict(branch=short(b), status=status, base=base, commits_ahead=ahead, added=a,
                         deleted=d, files=f, first=first or last, last=last,
                         last_author=ALIAS.get(author, author)))

# Contributors
def contrib(refs):
    c = collections.defaultdict(lambda: dict(commits=0, added=0, deleted=0, first=None, last=None, days=set()))
    cur = None
    for line in g('log', *refs, '--no-merges', '--numstat', '--format=@@%an|%cs').splitlines():
        if line.startswith('@@'):
            name, dt = line[2:].rsplit('|', 1)
            cur = c[ALIAS.get(name, name)]
            cur['commits'] += 1; cur['days'].add(dt)
            cur['first'] = min(cur['first'] or dt, dt); cur['last'] = max(cur['last'] or dt, dt)
        elif line.strip() and cur is not None:
            p = line.split('\t')
            if len(p) < 3 or p[0] == '-' or EXCL.search(p[2]):
                continue
            cur['added'] += int(p[0]); cur['deleted'] += int(p[1])
    return {k: {**v, 'days': len(v['days'])} for k, v in c.items()}

allc = contrib(['--remotes=origin'])
per_trunk = {t: contrib([t]) for t in TR}
for k, v in allc.items():
    v['on_primary'] = per_trunk[args.primary].get(k, {}).get('commits', 0)
    v['on_secondary'] = per_trunk[args.secondary].get(k, {}).get('commits', 0) if args.secondary else 0

dates = g('log', '--remotes=origin', '--no-merges', '--format=%cs').split()
months = collections.Counter(d[:7] for d in dates)

# Lines of code per extension in each trunk's tree
def loc(ref):
    paths = [p for p in g('ls-tree', '-r', '--name-only', ref).splitlines() if not EXCL.search(p)]
    buf = subprocess.run(['git', '-C', args.repo, 'cat-file', '--batch'],
                         input=('\n'.join(f'{ref}:{p}' for p in paths) + '\n').encode(),
                         capture_output=True).stdout
    i = 0; lines = collections.Counter(); files = collections.Counter()
    for p in paths:
        nl = buf.index(b'\n', i); hdr = buf[i:nl].split()
        if hdr[-1] == b'missing':
            i = nl + 1; continue
        size = int(hdr[2]); body = buf[nl + 1:nl + 1 + size]; i = nl + 2 + size
        if b'\0' in body[:8000]:
            continue
        name = p.split('/')[-1]
        ext = name.rsplit('.', 1)[-1] if '.' in name else 'other'
        lines[ext] += body.count(b'\n'); files[ext] += 1
    return dict(lines), dict(files)

loc_p = loc(args.primary)
loc_s = loc(args.secondary) if args.secondary else ({}, {})

json.dump(dict(primary=short(args.primary), secondary=short(args.secondary) if args.secondary else None,
               branches=branches, contrib=allc, months=dict(sorted(months.items())),
               active_days=len(set(dates)), loc_primary=loc_p, loc_secondary=loc_s),
          open(f'{args.outdir}/metrics.json', 'w'), indent=1)
print(f'wrote {args.outdir}/metrics.json: {len(branches)} branches, {len(allc)} authors')
