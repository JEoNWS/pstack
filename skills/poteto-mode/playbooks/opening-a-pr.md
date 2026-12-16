### Opening a PR

Invoked at the end of every other playbook.

Work from a git worktree off trunk, and keep unrelated work out of it. Rebase into small, landable commits. Run `/deslop` from `cursor-team-kit` over the diff before commit.

Title: `type(scope): subject`, naming a real symbol when one carries the change. Body: a one-minute briefing under 40 lines with these `##` headings in order, dropping empty ones: `## Why`, `## What changed`, `## Scope`, `## Tradeoffs` (only rejected alternatives a reviewer would otherwise ask about), `## Blast Radius`, `## Verification`. Write the body in the language the human writes in, and keep the title and commit messages in English.

Stack follow-ups by base branch. Open PRs ready, through the run's PR tool with `draft: false`. Without one, use `gh pr create` without `--draft`, or `origin pr create --status open` when Origin's CLI resolves the repository. Opening a PR does not start a babysit.

After the PR opens, start one verifier that did not write the code. In Orca it is an Orca worker. Elsewhere it is a subagent mapped by the Harness section of `SKILL.md`. It runs on another vendor's model than the code's author, from the `verifiers` line per **Match the model to the job** in `SKILL.md`. Its brief names the PR, the goal, and the language the human writes in, for its verdict, not what the author concluded. The verifier runs the change the way a user would, parent against head, and posts `PASS`, `PASS+NOTES`, or `FAIL` as a PR comment. A verifier that cannot reach the forge puts the verdict and its evidence in its report, and you post that text unchanged as the PR comment. On `FAIL`, fix the branch and start a fresh verifier. Stop once the automated checks are green and the latest verdict is `PASS` or `PASS+NOTES`. Never merge.
