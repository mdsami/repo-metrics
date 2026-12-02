# repo-metrics

A Claude Code skill that builds a code-metrics dashboard for any git repository. It reports the development span, every remote branch with its merge status and lines changed, merged pull requests by author and target branch, a contributor report with identity merging (AI assistants and bots are left out of the head count), and lines of code by file type.

Install in Claude Code:

```
/plugin install repo-metrics --marketplace mdsami/repo-metrics
```

Then, inside a repo, run `/repo-metrics`, or ask for "LOC metrics for all branches and merged PRs, development span, contributor report".

Requires git, Python 3, and the `gh` CLI signed in. Full documentation and screenshots: https://github.com/mdsami/repo-metrics
