# pstack in Orca

Orca runs each worker agent in its own tab and worktree, so the operator can watch it. Use this file when `ORCA_TERMINAL_HANDLE` is set and `orca --version` runs. Read the Harness section of `SKILL.md` first. This file changes only where some `Task` calls run. `<skill>` means the absolute path of the `poteto-mode` skill folder, the folder that holds `SKILL.md`, `worker.md` and this file's `harness/` folder.

Before you use an Orca command, check it against `orca orchestration <command> --help` and `orca skills get orchestration --full` on this machine. Never pass a flag they do not list.

## Which Task runs where

| `Task` | Where it runs |
| --- | --- |
| A `poteto-agent` that writes or verifies code in its own worktree | Orca worker |
| A `swarm` worker, an `arena` runner or an `interrogate` reviewer | Orca worker |
| A verifier in the `opening-a-pr`, `shipping`, `autopilot-full` or `autopilot-stack` playbook | Orca worker |
| A short read-only look, such as `how` or `recall`, or any `readonly: true` Task | Session subagent, mapped by the Harness section of `SKILL.md` |

Run at most 2 Orca workers at once. Start the next one when a worker reports.

## Starting a worker

1. Write the brief to a file with your file tool. Its first line is `Read <skill>/worker.md before anything else.` For a `poteto-agent`, the second line is `Read <skill>/SKILL.md in full, including its Principles section, before any work.` Then give the goal, the task, the branch, and the evidence that proves it is done. For a Codex worker, add: `Run no git commit, git push or gh, open no PR and start no verifier. Request escalated permissions for no command except orca. When a command fails in the sandbox, report the failure. Leave your changes uncommitted and list the changed files in your report.` Codex's sandbox can write only inside its worktree and cannot reach GitHub, so you commit a Codex worker's changes in its worktree, push, and open its PR per `playbooks/opening-a-pr.md`, and you post a Codex verifier's verdict as its PR comment. Windows HTTPS also fails in Codex's sandbox, so it cannot restore .NET packages. In a .NET repo, the repo's `orca.yaml` runs `dotnet restore` as `scripts.setup` and the repo's Orca setup policy waits for setup, you start a Codex worker with `--setup run`, and its brief adds `Build and test with --no-restore -p:UseSharedCompilation=false -nodeReuse:false.` Without the last two flags, two builds that run at once in the sandbox, such as a verifier's head and parent checkouts, fail to write `obj` and `bin`. If the repo has no such setup, tell the user and run no Codex worker that must build it.
2. Start the worker from your own workspace. Pick `--agent` with the `model` rows under Task fields. Pass `--task-title`, because without it Orca titles the Task with the brief's first line, the same `worker.md` line for every worker.

```text
orca orchestration worker-start --environment local --spec-file <file> --task-title <title> --worktree new-child --name <name> --base-branch <branch> --agent <agent>
```

3. Read the receipt. Note its dispatch id. If the receipt has `next`, follow it. If the start fails, do not run it again. Read `failedStage` and load `references/recovery-and-cleanup.md` with `orca skills get orchestration --reference references/recovery-and-cleanup.md`.
4. End your turn. Do not run `orca orchestration check`, `sleep` or a loop. `check` takes the mail that Orca would wake you with.

## Task fields

| Cursor | Orca |
| --- | --- |
| `Task` | `orca orchestration worker-start` as above |
| `subagent_type` | No flag. A `poteto-agent` gets the second brief line. |
| `environment: "cloud"` or `"local"` | `--environment local --worktree new-child --name <name>`. Orca makes a new worktree under yours. |
| `cloud_base_branch: <b>` | `--base-branch <b>`. Without it, pass the branch the work starts from. |
| `model` with a Claude slug, or no `model` | `--agent claude`, with `--model` and `--effort` for a Claude slug, mapped with the Models table in [`claude-code.md`](./claude-code.md), next to this file. `claude-opus-5-5-xhigh-fast` is `--model opus --effort xhigh`. |
| `model` with a `gpt-*` slug | `--agent codex`, `--model` the slug without its last token, `--effort` that last token. `gpt-6.3-astra-high` is `--agent codex --model gpt-6.3-astra --effort high`. |
| `model` with a `gemini-*` or other slug | Keep `--agent claude` and omit `--model`, so the worker runs on Claude's own default. Say so in your reply. When the seat must come from another vendor than the author or the parent, as a verifier, an `interrogate` reviewer, or an `arena` cross-judge does, drop that entry instead and say so. |
| `run_in_background: true` | Omit. Every worker runs on its own and Orca wakes you. |
| `resume` | Start a fresh worker with the earlier report in its brief, per **Fresh subagents by default**. Message a live worker with `orca orchestration send --to dispatch:<dispatch_id> --subject <text> --body-file <file>` only when the work needs its state. |
| `file_attachments` | List the paths in the brief. |

## When Orca wakes you

- A `worker_done` message carries the outcome, `succeeded` or `failed`. A failed outcome is a result. Never mark it completed.
- Read the worker's output with `orca orchestration worker-read --dispatch <dispatch_id>`. Then review its branch as you would any subagent's work.
- An `escalation` means the worker stopped without `worker_done`. Follow "When Orca wakes you" in `orca skills get orchestration --full`.
- A worker in a new worktree stays open when its receipt says `keepOpenByDefault`. When no one will use its chat, close it with `orca orchestration worker-release --dispatch <dispatch_id>`. Remove its worktree with `orca worktree rm --worktree <selector>` after its branch has landed or been dropped.

The worker reports with `orca orchestration send --type worker_done --task-id <task_id> --dispatch-id <dispatch_id> --outcome succeeded|failed --subject <text> --body-file <file>`. Orca puts these ids in the worker's brief, so the brief you write never needs them.
