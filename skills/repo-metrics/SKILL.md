---
name: repo-metrics
description: Use when the user asks for lines-of-code metrics, branch or merged-PR stats, development span, or a contributor report for a git repository. Builds a dashboard covering every remote branch and every pull request.
---

# Repo metrics report

Build a code-metrics report for the current git repository, covering every remote branch and every pull request.

## Steps

1. **Sync.** Run `git fetch --all --prune`. Use only remote branches (`origin/*`), not local ones.

2. **Exclusions.** Leave these out of all line counts: lockfiles (yarn.lock, package-lock.json, pnpm-lock.yaml), dist/ and build/ output, *.map, minified files, images and fonts, and tool folders (.serena/, graphify-out/).

3. **Development span.** Report the first and last commit date across all remote branches, the total number of days, the number of days with at least one commit, and how many days since the last commit. Also count non-merge commits per month.

4. **Trunks.** Find the default branch (`gh repo view --json defaultBranchRef`), plus any long-lived branch that most PRs target (check the PR base-branch counts). Report how far each trunk is ahead of or behind the others, and its last commit date.

5. **Branches.** For each remote branch, compare it with whichever trunk it is the fewest commits ahead of. Report status (merged, unmerged or trunk), commits ahead, lines added and deleted since the split (`git diff --numstat base...branch`), files changed, first and last commit date, and last author. Don't compare every branch with `main` alone: branches built on a second trunk would then each repeat that trunk's whole history.

6. **Lines of code.** Give line and file counts by file extension for the current tree of each trunk. Use `git cat-file --batch` and skip binary files.

7. **Contributors.** From `git log --remotes=origin --no-merges --numstat`, count each person's commits, lines added, deleted and net, first and last commit, span in days, active days, and commits on each trunk.
   - Merge identities that share an email address or a GitHub noreply ID. List every merge you made, and keep people separate when unsure.
   - Leave AI-assistant authors (Claude, bots) out of the contributor count, chart and table, but keep their commits in the overall totals. Say so in the notes.

8. **Pull requests.** Run `gh pr list --state all --limit 1000 --json number,title,author,additions,deletions,changedFiles,state,mergedAt,createdAt,headRefName,baseRefName`.
   - Report the number merged and the number closed without merging.
   - Break merged PRs down by author (PR count, lines added and deleted, median days open) and by target branch.
   - Map GitHub logins to the merged git identities.
   - Note that GitHub's line counts include lockfiles and that sync PRs count the same code twice.

9. **Output.** Publish a dashboard (Artifact quickstart with `intent: "other"`, then the Dashboard/Data type). Upload each dataset as a JSON file of `{rows, meta}`, with the collection scripts in `meta` so the numbers can be checked and rerun. The page has:
   - an opening sentence that states the main finding
   - figure cards: development span, active days, contributors (people only), lines per trunk, branch counts, PR counts
   - a commits-per-month bar chart
   - a contributors chart of lines added and deleted, plus a contributor table
   - PR tables by author, by target branch, and every merged PR
   - a branch table with a status filter
   - a lines-of-code by file type table
   - a collapsed "How these numbers were counted" note

10. **Reply.** In the terminal, give a short summary: the span, the trunks, the contributor table, and the counting caveats.

## Scripts

The scripts live in `scripts/`, next to this file. Write their output to the session's scratchpad.

1. Run `python3 scripts/collect.py OUT --primary origin/main [--secondary origin/<trunk>] [--aliases aliases.json]`.
   - Run it from inside the repo, or pass `--repo PATH`.
   - Run it once without `--aliases`, look at the author names, then write `aliases.json` (`{"name variant": "canonical name"}`) and run it again.
2. Run `gh pr list ... > OUT/prs.json`, using the command in step 8.
3. Run `python3 scripts/build.py OUT --repo-name owner/repo [--logins logins.json] [--ai-authors "Claude,dependabot[bot]"] [--alias-note "..."]`.
   - It writes six `{rows, meta}` dataset files and `index.html`.
   - It also writes `index_doc.json` (`{"text": page}`), ready to send as the dashboard's `files/index.html` document.
4. Upload the six JSON files as assets. Then write `dash/meta`, one `datasets/<id>` per file (kind `file`, format `json`, `fixed: true`) and `files/index.html` in one batch.

`scripts/dashboard-page.html` is the page template. `build.py` fills in its `{{PLACEHOLDERS}}`. When a repo has only one trunk, drop the second-trunk sentence, tile and columns from it.
