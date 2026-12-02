# repo-metrics

A Claude Code skill that builds a code-metrics dashboard for any git repository:

- **Development span**: the first and last commit, active days, and commits per month
- **Branches**: every remote branch, with its merge status and the lines changed since it split from its trunk
- **Pull requests**: merged and closed counts, plus breakdowns by author and by target branch (via `gh`)
- **Contributors**: commits, lines added and deleted, and active dates per person, with identity merging. AI assistants and bots are left out of the head count.
- **Lines of code** by file type for each trunk

Lockfiles, build output, source maps, images and fonts are left out of every line count.

## Demo

Screenshots use made-up sample data for a fictional repo (`acme/sample-app`), not a real project.

**Overview**: development span, contributor count, active days, lines per trunk, branch and PR counts, and commits per month.

![Overview](docs/screenshots/overview.png)

**Contributors**: lines added and deleted per person, with each person's span and active days. AI assistants and bots are left out.

![Contributors](docs/screenshots/contributors.png)

**Merged pull requests**: by author, by target branch, and every merged PR.

![Merged pull requests](docs/screenshots/prs.png)

**Branches and lines of code**: every remote branch with its status filter, plus lines of code by file type for each trunk.

![Branches and lines of code](docs/screenshots/branches.png)

## Install

In Claude Code (2.1.275 or later):

```
/plugin install repo-metrics --marketplace mdsami/repo-metrics
```

On older versions, add the marketplace first:

```
/plugin marketplace add mdsami/repo-metrics
/plugin install repo-metrics@mdsami-skills
```

Then, inside any repo, type `/repo-metrics` or ask for "LOC metrics for all branches and merged PRs, development span, contributor report".

## Requirements

- git, and Python 3.9 or later (standard library only)
- `gh` CLI, signed in, for pull request data
- To publish the dashboard: Claude Code with claude.ai artifacts. Without them, the JSON files and `index.html` stay in the output folder.

## Run the scripts by hand

```bash
git fetch --all --prune
python3 skills/repo-metrics/scripts/collect.py out --primary origin/main --secondary origin/develop
gh pr list --state all --limit 1000 \
  --json number,title,author,additions,deletions,changedFiles,state,mergedAt,createdAt,headRefName,baseRefName \
  > out/prs.json
python3 skills/repo-metrics/scripts/build.py out --repo-name owner/repo --ai-authors "Claude,dependabot[bot]"
```

Optional files:
- `aliases.json`: `{"jdoe": "Jane Doe"}`, merges author-name variants into one person
- `logins.json`: `{"jdoe-gh": "Jane Doe"}`, maps GitHub logins to those names

## License

MIT
