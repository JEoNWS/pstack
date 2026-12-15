---
name: create-unity-ci
description: "Write a GitHub Actions workflow that builds and tests a Unity game repo's plain .NET test projects and checks the pull request's title and body format on every pull request. Use for /create-unity-ci, \"set up CI for this Unity project\", or when a Unity repo has .NET tests but no workflow running them."
disable-model-invocation: true
---

# Create Unity CI

A Unity repo often keeps its game logic in plain C# projects with their own tests, which build and run without the Unity Editor. This skill writes `.github/workflows/ci.yml` that runs `dotnet build` and `dotnet test` for them on an ubuntu runner, so every pull request gets a failing check when a test breaks. A second job fails a pull request whose title or body breaks the PR format. Unity Test Runner jobs (EditMode/PlayMode, which need a licensed Editor) are out of scope here.

## 1. Interview the repo, not the user

Answer these from tracked files (`git ls-files`), never from what is on disk: Unity regenerates its own `.sln` and `Assembly-CSharp*.csproj` in the project root, usually git-ignored, and CI only sees what is committed.

- **Solution:** `git ls-files '*.sln' '*.slnx'`. Ignore a Unity-generated solution if one is tracked by mistake (it lists `Assembly-CSharp*` projects and points at `Library/`).
- **Test projects:** `git ls-files '*.csproj'`, then keep the ones named `*.Tests.csproj` or referencing `Microsoft.NET.Test.Sdk`. Check each is in the solution (`dotnet sln <sln> list`); if one is not, the workflow tests it by its own path.
- **SDK:** read `<TargetFramework>` / `<TargetFrameworks>` from every project the tests build, and `global.json` if tracked. `net10.0` needs SDK `10.0.x`; several frameworks need every matching SDK. A tracked `global.json` wins: use `global-json-file` instead of `dotnet-version`.
- **Builds without Unity:** a test project that references `UnityEngine*.dll` or anything under `Library/` or an Editor install will not build on the runner. Report it and leave it out; do not add Unity DLLs to the repo to make it build.
- **Existing workflow:** if `.github/workflows/ci.yml` exists, add the job to it instead of replacing it.

If there is no tracked .NET test project, say so and stop. Writing a workflow that tests nothing gives a green check that proves nothing.

## 2. Write the workflow

Use the paths exactly as `git ls-files` prints them: the runner's file system is case-sensitive and uses `/`. Fill every `<...>` from the interview. Use the current major version of each action (`gh api repos/actions/checkout/releases/latest --jq .tag_name`, same for `actions/setup-dotnet`).

```yaml
name: ci
on:
  pull_request:
    types: [opened, edited, synchronize, reopened]
  push:
    branches: [main]
jobs:
  dotnet:
    if: github.event.action != 'edited'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-dotnet@v6
        with:
          dotnet-version: <10.0.x>
      - run: dotnet build <path/to/Game.sln> --configuration Release
      - run: dotnet test <path/to/Game.sln> --configuration Release --no-build
  pr-format:
    if: github.event_name == 'pull_request'
    runs-on: ubuntu-latest
    env:
      PR_LANG: <ko>
      PR_REQUIRED_HEADINGS: Why,Verification
    steps:
      - uses: actions/checkout@v7
      - run: python3 .github/scripts/check_pr_format.py
        env:
          PR_TITLE: ${{ github.event.pull_request.title }}
          PR_BODY: ${{ github.event.pull_request.body }}
```

Use the repo's default branch for `push`. For a test project outside the solution, add `dotnet build` and `dotnet test` steps for its `.csproj` the same way.

`edited` reruns the format check when someone fixes the title or body, and the `if:` on `dotnet` keeps a text edit from rebuilding. Pass the title and body through `env:`, never as `${{ }}` inside `run:`: they are text anyone opening a pull request controls, and inline they run as shell.

## 3. Check the pull request's format

A PR format written only in a document gets broken, so the `pr-format` job checks it. Copy `scripts/check_pr_format.py` from this skill's folder to `.github/scripts/check_pr_format.py` in the repo. It needs only Python 3, which the runner has, and checks three things:

- **Title** is `type(scope): subject`, with a known type and a scope.
- **Headings:** every `##` heading in the body is one of `Why`, `What changed`, `Scope`, `Tradeoffs`, `Blast Radius`, `Verification` (the list in poteto-mode's `playbooks/opening-a-pr.md`), in that order, and each required one is there.
- **Language:** at least half the letters outside code blocks, inline code, URLs and headings belong to the repo's language.

Each failure prints what is wrong and how to fix it. The repo's settings live in one place, the `env:` of the `pr-format` job: `PR_LANG` (`ko` or `en`) and `PR_REQUIRED_HEADINGS` (comma-separated, may be empty). Take the language the repo's docs and past pull requests are written in, and require `Why,Verification` unless the repo already says otherwise.

## 4. Prove it by running once

A workflow that was never run is a draft. Before handing it over:

1. Run every `run:` line from the file locally, in order, from the repo root, copied verbatim. Each must exit 0 and the test step must report at least one test run.
2. Break one test on purpose, run every `run:` line again in order (the test line has `--no-build`, so without the build line it tests the old DLL and passes), confirm the test step exits non-zero, then restore the test and run them once more to see exit 0.
3. Run the format check with the settings copied from the `pr-format` job, once on a title with no scope (`PR_TITLE='docs: x'`, any body) and once on the title and body of the pull request you are about to open. The first must exit 1 and name the missing scope, the second must print `PR format: ok`. With an open pull request, `PR_TITLE="$(gh pr view <n> --json title -q .title)" PR_BODY="$(gh pr view <n> --json body -q .body)"` feeds it the real text.
4. Check the file parses as YAML (`python -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))" .github/workflows/ci.yml`, or any YAML parser present).

A local run is a stand-in for the runner: it does not prove the ubuntu SDK install, path case, or line endings. Nor does it prove the `pull_request` trigger. Say so, and name the first pull request whose check runs will prove them: its `pr-format` check must appear and rerun when its body is edited.
