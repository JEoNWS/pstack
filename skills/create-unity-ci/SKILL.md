---
name: create-unity-ci
description: "Write a GitHub Actions workflow that builds and tests a Unity game repo's plain .NET test projects on every pull request. Use for /create-unity-ci, \"set up CI for this Unity project\", or when a Unity repo has .NET tests but no workflow running them."
disable-model-invocation: true
---

# Create Unity CI

A Unity repo often keeps its game logic in plain C# projects with their own tests, which build and run without the Unity Editor. This skill writes `.github/workflows/ci.yml` that runs `dotnet build` and `dotnet test` for them on an ubuntu runner, so every pull request gets a failing check when a test breaks. Unity Test Runner jobs (EditMode/PlayMode, which need a licensed Editor) are out of scope here.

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
  push:
    branches: [main]
jobs:
  dotnet:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-dotnet@v6
        with:
          dotnet-version: <10.0.x>
      - run: dotnet build <path/to/Game.sln> --configuration Release
      - run: dotnet test <path/to/Game.sln> --configuration Release --no-build
```

Use the repo's default branch for `push`. For a test project outside the solution, add `dotnet build` and `dotnet test` steps for its `.csproj` the same way.

## 3. Prove it by running once

A workflow that was never run is a draft. Before handing it over:

1. Run every `run:` line from the file locally, in order, from the repo root, copied verbatim. Each must exit 0 and the test step must report at least one test run.
2. Break one test on purpose, run every `run:` line again in order (the test line has `--no-build`, so without the build line it tests the old DLL and passes), confirm the test step exits non-zero, then restore the test and run them once more to see exit 0.
3. Check the file parses as YAML (`python -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))" .github/workflows/ci.yml`, or any YAML parser present).

A local run is a stand-in for the runner: it does not prove the ubuntu SDK install, path case, or line endings. Say so, and name the first pull request whose check run will prove them.
