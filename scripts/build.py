#!/usr/bin/env python3
"""Turn metrics.json (from collect.py) and prs.json (from gh) into dashboard datasets.

Usage:
  gh pr list --state all --limit 1000 \
    --json number,title,author,additions,deletions,changedFiles,state,mergedAt,createdAt,headRefName,baseRefName \
    > OUTDIR/prs.json
  python3 build.py OUTDIR --repo-name owner/repo [--logins logins.json]
                   [--ai-authors "Claude,dependabot[bot]"] [--alias-note "..."] [--snapshot 2026-01-31]

Writes OUTDIR/{overview,contributors,monthly,branches,prs,loc}.json, each {rows, meta},
and OUTDIR/index.html filled from dashboard-page.html.
logins.json maps GitHub logins to the canonical names used in aliases.json.
"""
import argparse, datetime as dt, json, os

here = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument('outdir')
ap.add_argument('--repo-name', required=True, help='owner/repo, shown on the page')
ap.add_argument('--logins', help='JSON file: {"github-login": "canonical name"}')
ap.add_argument('--ai-authors', default='Claude', help='comma-separated author names that are AI assistants or bots')
ap.add_argument('--alias-note', default='none', help='one sentence listing the identity merges made')
ap.add_argument('--snapshot', default=dt.date.today().isoformat(), help='snapshot date, YYYY-MM-DD')
args = ap.parse_args()

O = args.outdir
m = json.load(open(f'{O}/metrics.json'))
prs = json.load(open(f'{O}/prs.json'))
LOGIN = json.load(open(args.logins)) if args.logins else {}
AI = {a.strip() for a in args.ai_authors.split(',') if a.strip()}
D = lambda s: dt.date.fromisoformat(s[:10])
snap = D(args.snapshot)
code = [{'label': n, 'value': open(os.path.join(here, n)).read(), 'type': 'code', 'lang': 'python'}
        for n in ('collect.py', 'build.py')]
base_meta = code + [
    {'label': 'Repository', 'value': f'{args.repo_name}, remote branches as fetched {args.snapshot}'},
    {'label': 'Excluded from line counts', 'value': 'lockfiles, dist/build output, source maps, images/fonts, .serena/, graphify-out/'},
]

def dump(name, rows, extra=()):
    json.dump({'rows': rows, 'meta': base_meta + list(extra)}, open(f'{O}/{name}.json', 'w'))

P, S = m['primary'], m['secondary']

contrib = []
for k, v in sorted(m['contrib'].items(), key=lambda x: -x[1]['commits']):
    contrib.append(dict(contributor=k, is_ai=k in AI, commits=v['commits'], added=v['added'], deleted=v['deleted'],
                        net=v['added'] - v['deleted'], first=v['first'], last=v['last'],
                        span_days=(D(v['last']) - D(v['first'])).days + 1, active_days=v['days'],
                        commits_on_primary=v['on_primary'], commits_on_secondary=v['on_secondary']))
dump('contributors', contrib, [{'label': 'Identity merges', 'value': args.alias_note}])

dump('monthly', [dict(month=k, commits=v) for k, v in m['months'].items()])

br = sorted(m['branches'], key=lambda x: (x['status'] != 'trunk', x['status'] != 'open', -x['added']))
dump('branches', br, [{'label': 'Base', 'value': 'Each branch is compared with the trunk it is fewest commits ahead of; lines = git diff --numstat base...branch.'}])

pr = []
for p in prs:
    if p['state'] != 'MERGED':
        continue
    opened = dt.datetime.fromisoformat(p['createdAt'].replace('Z', '+00:00'))
    merged = dt.datetime.fromisoformat(p['mergedAt'].replace('Z', '+00:00'))
    login = (p.get('author') or {}).get('login', 'unknown')
    pr.append(dict(number=p['number'], title=p['title'], author=LOGIN.get(login, login), base=p['baseRefName'],
                   head=p['headRefName'], additions=p['additions'], deletions=p['deletions'], files=p['changedFiles'],
                   created=p['createdAt'][:10], merged=p['mergedAt'][:10],
                   days_open=round((merged - opened).total_seconds() / 86400, 1)))
pr.sort(key=lambda x: -x['number'])
dump('prs', pr, [{'label': 'Counting note', 'value': 'GitHub line counts include lockfiles, and sync PRs repeat code already counted in feature PRs.'}])

lp, fp = m['loc_primary']; ls, fs = m['loc_secondary']
loc = [dict(ext=e, lines_primary=lp.get(e, 0), files_primary=fp.get(e, 0),
            lines_secondary=ls.get(e, 0), files_secondary=fs.get(e, 0))
       for e in sorted(set(lp) | set(ls), key=lambda e: -(ls.get(e, 0) + lp.get(e, 0)))]
dump('loc', loc)

firsts = [v['first'] for v in m['contrib'].values()]; lasts = [v['last'] for v in m['contrib'].values()]
sec = next((b for b in br if b['branch'] == S), None)
ov = dict(first_commit=min(firsts), last_commit=max(lasts), span_days=(D(max(lasts)) - D(min(firsts))).days + 1,
          active_days=m['active_days'], commits=sum(v['commits'] for v in m['contrib'].values()),
          contributors=sum(1 for c in contrib if not c['is_ai']), branches=len(br),
          open_branches=sum(b['status'] == 'open' for b in br), merged_branches=sum(b['status'] == 'merged' for b in br),
          prs_merged=len(pr), prs_closed_unmerged=sum(p['state'] == 'CLOSED' for p in prs),
          loc_primary=sum(lp.values()), loc_secondary=sum(ls.values()),
          ts_primary=lp.get('ts', 0), ts_secondary=ls.get('ts', 0),
          secondary_ahead=sec['commits_ahead'] if sec else 0,
          primary_last=next(b['last'] for b in br if b['branch'] == P),
          days_since_last=(snap - D(max(lasts))).days)
dump('overview', [ov])

page = open(os.path.join(here, 'dashboard-page.html')).read()
ai_found = sorted(c['contributor'] for c in contrib if c['is_ai'])
for k, v in {'{{REPO}}': args.repo_name.split('/')[-1], '{{REPO_FULL}}': args.repo_name,
             '{{SNAPSHOT}}': snap.strftime('%-d %b %Y'), '{{PRIMARY}}': P, '{{SECONDARY}}': S or P,
             '{{ALIAS_NOTE}}': args.alias_note, '{{AI_NOTE}}': ', '.join(ai_found) or 'none found'}.items():
    page = page.replace(k, v)
open(f'{O}/index.html', 'w').write(page)
json.dump({'text': page}, open(f'{O}/index_doc.json', 'w'))
print(json.dumps(ov, indent=1))
