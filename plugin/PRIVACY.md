# Privacy policy: repo-metrics

Last updated: 2 December 2026

repo-metrics is a Claude Code skill. It has no server of its own, and the author collects nothing.

## What it reads

- **Git history of the repository you run it in:** commit authors' names and email addresses, commit dates, branch names and line counts.
- **Pull request data from GitHub,** through your own signed-in `gh` CLI: PR numbers, titles, author logins, dates and line counts.

Email addresses are used only to decide which author names belong to the same person. They are not written to the dashboard.

## What it stores, and where

- Temporary working files in Claude Code's session scratch folder on your computer.
- A dashboard published to **your own claude.ai account**. It holds contributor names, commit and line counts, branch names and PR titles. The dashboard is private until you share it, and you can delete it at any time.

## What it sends elsewhere

Nothing. The skill sends no data to the plugin author or to any service other than GitHub (read-only, with your credentials) and your claude.ai account. Anthropic's handling of your Claude Code and claude.ai data is covered by Anthropic's own privacy policy.

## Retention

The plugin author retains no data. Scratch files last as long as your Claude Code session folder, and dashboards last until you delete them.

## Contact

Open an issue at https://github.com/mdsami/repo-metrics/issues.
