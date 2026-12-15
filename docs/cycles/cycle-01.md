# 주기 01 — pstack 포크를 Orca·Windows·Unity·한국어에 맞추기 (1차)

## 정한 것
- AI 개발 아키텍쳐 4판은 pstack 복사본(backnotprop/pstack)을 JEoNWS/pstack으로 정식 포크해 고쳐 만든다. 원본 갱신은 `upstream` 브랜치와 git merge로 받는다.
- 포크는 특정 프로젝트(OpenSea)에 묶이지 않는 Unity 게임 공용이다. 프로젝트 전용(빌드·테스트 명령, 조종 스킬, 린트, 기능 목록)은 그 프로젝트 저장소에 둔다.
- Orca를 쓴다(가시성). 워커는 처음에 Claude만 쓴다. Codex는 나중에 리뷰 자리에.
- 프로젝트는 GitHub 비공개 저장소 + PR + 자동 시험(GitHub Actions)으로 돈다.
- 합치기 전 확인은 pstack 그대로: 자동 시험 통과 + 코드를 안 쓴 에이전트가 실제로 돌려 본 PASS. 의견으로는 못 막고 실패하는 실행으로만 막는다.
- main 합치기는 사람이 한다. 에이전트는 "합칠 준비 됨"까지.
- 고칠 것 1·2·4·6을 이번에, 3(Unity 조종)·5(C# 규칙)·7(덜어내기)은 다음 주기들에.
- 사람에게 하는 말(대화·질문·보고)과 PR 본문은 사람이 쓰는 언어로. 커밋 메시지·PR 제목은 영어 `type(scope): subject` 그대로.
- 원본을 따라가기 쉽게, 원본 파일은 몇 줄만 고치고 되도록 새 파일에 넣는다.
- 처음 적용할 프로젝트는 OpenSea. OpenSea를 GitHub에 올리고 설치하는 것은 다음 주기.

## 구조
| 기능 | 어디에 | 어떻게 | 테스트 (작동하는지 하나) |
| --- | --- | --- | --- |
| 1. Orca 연결 | `docs/harness/orca.md` (새), `skills/poteto-mode/SKILL.md` 「Harness」에 한 줄 | `ORCA_TERMINAL_HANDLE`이 있고 `orca`가 돌면 이 문서를 따른다. 자기 워크트리에서 코드를 쓰거나 검증하는 `Task`(poteto-agent, `swarm`·`arena`·`interrogate` 후보, `shipping`·`autopilot` 검증자)는 Orca 워커로 띄운다: 지시를 파일에 쓰고 `orca orchestration worker-start --environment local --spec-file <파일> --worktree new-child --name <이름> --base-branch <브랜치> --agent claude`, 턴을 끝내고 Orca가 깨우면 `worker_done` 보고를 읽는다. 읽기만 하는 짧은 조사(`how`, `recall` 등)는 세션 안 서브에이전트 그대로. 동시에 워커 2개까지. 다른 회사 모델 자리는 Claude Code 대응표처럼 Claude로 채우고 그렇다고 말한다. Orca 명령은 이 컴퓨터의 `orca` 도움말과 `orca skills get orchestration --full`로 확인해 쓴다 | 문서대로 Orca 워커 하나를 실제로 띄워 작은 일을 시키고 `worker_done`을 받는다 (명령과 결과를 보고) |
| 6. 사람의 언어로 | `skills/poteto-mode/SKILL.md` 「Writing the reply」, `skills/poteto-mode/worker.md` PR 본문 줄, `skills/poteto-mode/playbooks/opening-a-pr.md` 본문 줄, `skills/unslop/SKILL.md` | 대화·질문·보고·PR 본문은 사람이 쓰는 언어로, 커밋 메시지·PR 제목은 영어 형식 그대로라는 한 문장씩. unslop에는 영어가 아닌 글에는 각 규칙의 뜻을 적용하고 단어 목록은 영어에만 적용한다는 한 줄 | 없음 (지시문) |
| 2. Windows에서 돌게 | `skills/poteto-mode/scripts/` (`watch-pr`, `bootstrap.ts`, `worktree-audit.sh`), `skills/show-me-your-work/scripts/log.sh`, `skills/statechart` 실행, `playbooks/worktree-cleanup.md` 6단계, `README.md` 준비물 | 이 컴퓨터(Git Bash)에서 하나씩 돌려 보고 실제로 깨지는 곳만 가장 작게 고친다. 도구가 없어서만 안 되는 것(`jq`)은 README 준비물에 설치 줄을 적는다. 시뮬레이터·Xcode 정리는 macOS에서만 한다는 한 줄 | `bun test`(watch-pr 시험)가 통과하고, 각 스크립트의 한 번 실행 결과를 보고 |
| 4. Unity 자동 시험 틀 | `skills/create-unity-ci/SKILL.md` (새), 같은 폴더 `agents/openai.yaml` (`mirror-assets/codex-policy.py`로 생성) | `create-verification-skill`처럼 사람이 부르는 스킬. 프로젝트를 살펴 .NET 테스트 프로젝트(`.sln`, `*.Tests.csproj`)가 있으면 `.github/workflows/ci.yml`에 ubuntu 실행기로 `dotnet build`·`dotnet test` 작업을 쓴다. Unity 테스트 작업은 3번과 함께 다음 주기에 | 임시 저장소에 작은 .NET 테스트 프로젝트를 만들고 스킬대로 만든 `ci.yml`의 명령을 그대로 로컬에서 돌려 통과한다. 실제 GitHub 초록불은 다음 주기 OpenSea 첫 PR에서 |

기능 1과 6은 같은 파일(`skills/poteto-mode/SKILL.md`)을 고쳐서 워커 하나에게 묶는다. 2와 4는 각자 워커 하나. 워커는 이 저장소(`D:\Work\WSPlayGround\pstack`)에서 `cycle-01`로부터 자기 git 워크트리를 만들어 일한다.

사람 승인: 2026-12-15 「굿」
테스트 변경 승인: skills/poteto-mode/scripts/watch-pr/github.test.ts (2026-12-15 「ㅇㅇ 등록하고 나 방식으로 해」, 가짜 gh를 Windows에서도 돌게)

## 보고
| 기능 | 결과 | 확인한 것 (명령과 실패 수) | 사람이 볼 것 |
| --- | --- | --- | --- |
| 1. Orca 연결 | 통과, 합침 (검증 1회) | `docs/harness/orca.md`의 Orca 명령·옵션을 `orca orchestration <cmd> --help`와 대조해 모두 있음. 실제 실행 2번: `--worktree current`로 띄운 워커가 `worker_done` 보냄, 그 뒤 pstack을 Orca에 등록하고 `worker-start ... --worktree new-child --name orca-newchild-check --repo path:D:/Work/WSPlayGround/pstack --base-branch cycle-01 --agent claude`로 띄운 워커가 새 작업 폴더(브랜치 `Nexelon-JeonWS/orca-newchild-check`, a3caf81)에서 `worker_done` 보냄. 실패 0 | Orca 화면에 작업과 워커 탭이 뜨는지. 다른 저장소에서 띄울 때는 문서 명령에 `--repo`가 하나 더 필요함(대상 저장소 안에서는 불필요). 이 컴퓨터의 Serena가 작업 폴더마다 `.serena/`를 만들어 `orca worktree rm`이 `--force` 없이는 실패함. 막지 않는 지적: 문서가 swarm·arena·interrogate의 일꾼을 모두 "runner"라고 부름 |
| 6. 사람의 언어로 | 통과, 합침 (검증 1회) | 파일 네 곳에 문장 하나씩만 들어감(diff 확인). 영어로 지시한 Orca 워커가 한국어로 보고함 | 다음 PR 본문이 한국어로 나오는지 |
| 2. Windows에서 돌게 | 통과, 합침 (검증 1회) | `bun test` (skills/poteto-mode/scripts): 고치기 전 55 통과 1 실패 → 56 통과 0 실패. `bun run typecheck` 0. `worktree-audit.sh`: 고치기 전 최근 대화가 있는 작업 폴더도 "지워도 됨" → 고친 뒤 "최근 대화 있음" (재현 저장소로 확인). log.sh, watch-pr, statechart 한 번씩 실행 | `jq`, `ripgrep` 설치(README "Requirements on Windows"). statechart의 실제 모델 검사는 Java 도구 다운로드가 필요해 안 돌림. 막지 않는 지적: README의 Node 버전 범위가 statechart 문서와 조금 다름(23.0–23.5 포함) |
| 4. Unity 자동 시험 틀 | 통과, 합침 (검증 2회, 1회 불통과 후 고침) | 검증이 스킬 문서만 보고 임시 저장소에서 따라 함: 빌드·테스트 통과, 테스트를 깨면 실패(종료 1), 되돌리면 통과. `codex-policy.py --check` 0. 첫 검증에서 "테스트 줄만 다시 돌리면 깨진 테스트가 통과로 나오는" 문제를 잡아 한 줄 고침 | 실제 GitHub에서 초록불이 뜨는지는 다음 주기 OpenSea 첫 PR에서 |
