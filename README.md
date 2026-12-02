<p align="center">
  <img src="plugin/.claude-plugin/icon.png" alt="repo-metrics icon" width="128" height="128">
</p>

# repo-metrics

A Claude Code skill that builds a code-metrics dashboard for any git repository:

- **Development span**: the first and last commit, active days, and commits per month
- **Branches**: every remote branch, with its merge status and the lines changed since it split from its trunk
- **Pull requests**: merged and closed counts, plus breakdowns by author and by target branch (via `gh`)
- **Contributors**: commits, lines added and deleted, and active dates per person, with identity merging. AI assistants and bots are left out of the head count.
- **Lines of code** by file type for each trunk

Lockfiles, build output, source maps, images and fonts are left out of every line count.

## Install

Anyone can install it in Claude Code with:

```
/plugin install repo-metrics --marketplace mdsami/repo-metrics
```

On older versions of Claude Code (before 2.1.275), add the marketplace first:

```
/plugin marketplace add mdsami/repo-metrics
/plugin install repo-metrics@mdsami-skills
```

Restart Claude Code if the skill doesn't appear straight away. To get later versions, run `/plugin marketplace update mdsami-skills`. To remove it, run `/plugin uninstall repo-metrics@mdsami-skills`.

## Usage

Open Claude Code inside the git repository you want to measure, then either type the command:

```
/repo-metrics
```

or ask in your own words, for example:

- "Lines of code metrics for all branches and merged PRs, development span, contributor report"
- "Who contributed most to this repo, and over what period?"
- "How many branches are still unmerged, and how big are they?"

Claude then:

1. Fetches every remote branch (`git fetch --all --prune`).
2. Finds the trunks: the default branch, plus any long-lived branch that most PRs target.
3. Runs `collect.py`, then merges author names that share an email address into one person. It keeps people separate when unsure, and lists every merge it made.
4. Pulls pull request data with `gh`.
5. Builds the datasets with `build.py` and publishes a private dashboard to your claude.ai account.
6. Replies with a short summary: the span, the trunks, the top contributors and the counting caveats.

The dashboard is private until you share it from its Share menu. Its numbers are a snapshot; ask Claude to run it again for fresh numbers.

Tips:

- Name a second trunk yourself if you have one, for example "compare against `develop` too".
- Mark bots and AI assistants so they aren't counted as people, for example "treat `renovate[bot]` as a bot".
- For a single trunk, say so, and Claude drops the second-trunk parts of the page.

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

## Requirements

- git, and Python 3.9 or later (standard library only)
- `gh` CLI, signed in, for pull request data
- To publish the dashboard: Claude Code with claude.ai artifacts. Without them, the JSON files and `index.html` stay in the output folder.

## Run the scripts by hand

The plugin itself contains only the skill. The optional helper scripts sit in `scripts/` at the top of this repository; Claude writes its own scripts when it runs the skill.


```bash
git fetch --all --prune
python3 scripts/collect.py out --primary origin/main --secondary origin/develop
gh pr list --state all --limit 1000 \
  --json number,title,author,additions,deletions,changedFiles,state,mergedAt,createdAt,headRefName,baseRefName \
  > out/prs.json
python3 scripts/build.py out --repo-name owner/repo --ai-authors "Claude,dependabot[bot]"
```

Optional files:
- `aliases.json`: `{"jdoe": "Jane Doe"}`, merges author-name variants into one person
- `logins.json`: `{"jdoe-gh": "Jane Doe"}`, maps GitHub logins to those names

## License

MIT
