# 주기 02 — OpenSea를 GitHub에 올리고 3판을 걷어내고 pstack을 붙이기

## 정한 것
- 이 주기(설치)까지는 AIArchitexture 세션에서 하고, 다음 주기부터 Orca에서 OpenSea를 열고 `/poteto-mode`로 일한다. AIArchitexture는 그 뒤 은퇴.
- 자동 시험은 GitHub이 빌려주는 ubuntu 서버에서 돌린다. Unity 테스트를 붙일 때 이 PC 실행기를 다시 정한다.
- OpenSea의 3판 장치(git 훅, Claude 훅, 에이전트, `arch-*` 스킬, `arch.json`, slot-1 작업 폴더)는 걷어내고, 프로젝트 문서는 남긴다. 그 일은 GitHub 자동 시험과 pstack 검증자가 맡는다.
- pstack은 이 PC 사용자 폴더에 한 번 설치한다(`-g`). OpenSea 저장소에는 pstack 파일을 넣지 않는다.
- 저장소는 Nexelon-JeonWS/OpenSea (비공개).
- 보호 브랜치는 켜지 않는다(무료). main은 사람만 합친다는 것은 약속으로 지킨다.
- OpenSea 커밋 메시지·PR 제목도 앞으로 영어 `type(scope): subject`. 지난 커밋은 그대로.
- 기획은 push하지 않는다. OpenSea의 첫 push와 PR 브랜치 push는 사람이 한다. `core.hooksPath` 해제도 사람이 한다(기획에게 막힌 명령).

## 구조
| 기능 | 어디에 | 어떻게 | 테스트 (작동하는지 하나) |
| --- | --- | --- | --- |
| 0. Orca 문서를 스킬 안으로 (pstack) | `docs/harness/orca.md` → `skills/poteto-mode/harness/orca.md`로 옮김, `skills/poteto-mode/SKILL.md` 「Harness」의 Orca 줄 경로 | 설치 도구(`npx skills add`)는 `skills/<이름>/` 폴더만 복사해서 저장소의 `docs/`는 설치되지 않는다. Orca 문서를 `poteto-mode` 스킬 폴더 안으로 옮기고, Orca 줄이 이 SKILL.md 옆의 `harness/orca.md`를 가리키게 고친다. 원본 쪽 `docs/harness/*.md`는 건드리지 않는다 | 임시 폴더에 `npx skills add <포크 경로>`로 `poteto-mode`만 설치한 뒤 설치된 폴더에 `harness/orca.md`가 있고, SKILL.md의 Orca 줄이 가리키는 경로가 그 파일이다 |
| 1. 3판 걷어내기 (OpenSea) | OpenSea 브랜치 `pstack-setup`(main ba1707a에서): `.githooks/`, `.claude/hooks/`, `.claude/agents/`, `.claude/skills/arch-*`, `.claude/arch.json` 삭제, `.claude/settings.json`은 `enabledPlugins`(ponytail)만 남김, `docs/pipeline.md`·`docs/cycle-checklist.md`(3판 절차) 삭제, `CLAUDE.md` 다시 씀, `docs/conventions.md` 커밋 절, `docs/decision-log.md`에 결정 한 줄 | `CLAUDE.md`는 프로젝트 칸의 게임 사실(엔진·서버·데이터, 읽을 문서, 코드 규칙, 규칙표, 미뤄 두고 묻는 것)을 남기고, 3판 공통·유니티 덧붙임 구간과 에이전트·레인·게이트·역할 훅 줄을 뺀다. 대신 "작업은 `/poteto-mode`", 빌드·테스트 명령(`dotnet build Server/OpenSea.sln`, `dotnet test`), 자동 시험(`.github/workflows/ci.yml`), 커밋 형식(영어 `type(scope): subject`)을 적는다. 규칙표의 "목표 부합 검사"는 "검증자"로. `docs/tickets/`, 나머지 문서는 그대로. 결정 로그에 "개발 구조를 4판(JEoNWS/pstack 포크)으로 바꿈, 3판 장치 제거" 한 줄 | `git ls-files .githooks .claude/hooks .claude/agents .claude/arch.json docs/pipeline.md` 결과가 비고, `rg "arch\.json|/arch-|role-guard|slot-" CLAUDE.md docs/conventions.md`가 0건, `dotnet build`·`dotnet test` 실패 0이고 테스트 수가 main과 같다 |
| 2. 자동 시험 (OpenSea) | 같은 `pstack-setup` 브랜치, `.github/workflows/ci.yml` (새) | pstack `create-unity-ci` 스킬을 그대로 따라 쓴다 (`Server/OpenSea.sln`, net10.0, ubuntu) | 스킬 3단계대로 `run:` 줄을 로컬에서 그대로 돌려 통과, 테스트 하나를 깨면 실패, 되돌리면 통과. GitHub 초록불은 첫 PR에서 |
| 3. pstack 설치 (이 PC) | `~/.claude/skills/` (Orca 세션도 같은 폴더를 씀: `ORCA_CLAUDE_CONFIG_DIR=C:\Users\Nexelon-N\.claude`) | 기능 0이 합쳐진 뒤, 포크 폴더 `D:/Work/WSPlayGround/pstack`(주기 브랜치)에서 `npx skills add <경로> -g`로 Claude Code에 전체 설치. 명령과 옵션은 `npx skills add --help`로 확인. 이미 있는 사용자 스킬(plannotator 등)과 이름이 겹치면 설치하지 않고 보고. 사람이 main에 합친 뒤에는 `JEoNWS/pstack`에서 다시 받는다 | `~/.claude/skills/poteto-mode/SKILL.md`에 Orca 줄이 있고 `~/.claude/skills/poteto-mode/harness/orca.md`가 있다. `~/.claude/skills/create-unity-ci/SKILL.md`가 있다 |
| 4. GitHub 저장소 | Nexelon-JeonWS/OpenSea | 사람이 만듦(2026-12-15, 비공개·비어 있음 확인). 기획이 OpenSea에 `origin`(https://github.com/Nexelon-JeonWS/OpenSea.git)을 단다. 사람이 `core.hooksPath`를 풀고 main을 push한다. 기획이 3판 slot-1 작업 폴더와 브랜치 `cycle-07-T42`(main에 없는 커밋 0개)를 지운다. 기능 1·2를 `pstack-setup`에 합친 뒤 사람이 그 브랜치를 push하고, 기획이 `gh pr create`로 PR을 연다 | `gh repo view`가 PRIVATE, 원격 main이 ba1707a, 새로 clone해서 LFS 파일 31개가 받아진다. 첫 PR의 자동 시험이 초록불 |

순서: 사람이 `core.hooksPath`를 푼다 → 기능 0(pstack 워커)과 기능 1·2(OpenSea 워커 하나, 같은 브랜치라 묶음)를 동시에 → 기능 0 합친 뒤 기능 3 → 기능 4.
OpenSea 워커는 `git -C <OpenSea> worktree add`로 OpenSea 밖 폴더(`D:/Work/WSPlayGround/opensea-wt/`)에 작업 폴더를 만든다.

사람 승인: 2026-12-15 「ㅇㅇ 진행해 훅 경로 풀었어」

## 보고
| 기능 | 결과 | 확인한 것 (명령과 실패 수) | 사람이 볼 것 |
| --- | --- | --- | --- |
| 0. Orca 문서를 스킬 안으로 | 통과, 합침 (검증 2회, 1회 불통과 후 고침) | 깨끗한 clone에서 `npx skills add <clone> -p -s poteto-mode -a claude-code --copy -y`: 바꾸기 전 `harness/orca.md` 없음 → 바꾼 뒤 있음, Orca 줄이 그 파일을 가리킴. `codex-policy.py --check` 0. 첫 검증이 문서 안의 "your harness file"이 사라진 문장을 가리키는 것을 잡아 한 구절 고침 | 설치본의 Models 표(`docs/harness/claude-code.md`)는 설치되지 않음(문서에 그렇게 적힘). `SKILL.md:106`의 antigravity 문서도 같은 처지(원본 줄, 범위 밖) |
| 1. 3판 걷어내기 | 통과 (검증 1회), PR #1 | `git ls-files` 3판 파일 0개, `rg` 0건, `dotnet build` 0 오류, `dotnet test` Core 221 + Server 78 통과 0 실패(main과 같음). 게임 코드·데이터 변경 0. `CLAUDE.md`를 옛 판과 줄 단위로 비교해 남길 것이 모두 있음 | 남은 3판 흔적: `docs/decision-log.md` 교훈 규칙의 `/arch-correct`, `docs/data-map.md:7`, `docs/design-principles.md:91`, `.gitattributes:41`, 규칙표의 "레인" |
| 2. 자동 시험 | 통과 (검증 1회), PR #1 초록불 | 로컬: `run:` 줄 그대로 통과, 테스트를 깨면 종료 1, 되돌리면 통과. GitHub: https://github.com/Nexelon-JeonWS/OpenSea/pull/1 의 `dotnet` 작업 57초 통과, Server 78 + Core 221 통과 0 실패 | 없음 |
| 3. pstack 설치 | 통과 (검증 1회) | `npx -y skills add D:/Work/WSPlayGround/pstack -g -a claude-code --skill '*' --copy -y --no-telemetry`: 61개 복사. 커밋된 cycle-02와 `diff -r` 차이 0, 링크 0, 기존 사용자 스킬 8개 그대로 | 설치 기록(`~/.agents/.skill-lock.json`)의 출처가 로컬 포크 폴더. pstack을 main에 합친 뒤 `JEoNWS/pstack`에서 다시 받을 것. 새 세션에서 `/poteto-mode`가 뜨는지는 다음 주기 첫 사용 때 |
| 4. GitHub 저장소 | 완료 | `gh repo view`: PRIVATE. 원격 main ba1707a. 새 clone에서 LFS 31개 모두 내용까지 받아짐. 3판 slot-1 작업 폴더와 `cycle-07-T42`(main에 없는 커밋 0) 삭제. PR #1 열림 | PR #1을 보고 합치기. 받기 전에 메인 폴더의 `.claude/settings.json` 로컬 변경을 버릴 것 |
