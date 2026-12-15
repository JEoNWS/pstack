# JEoNWS/pstack 포크

이 저장소 [JEoNWS/pstack](https://github.com/JEoNWS/pstack)은 [backnotprop/pstack](https://github.com/backnotprop/pstack)의 포크입니다. backnotprop/pstack은 Cursor의 pstack을 따로 쓸 수 있게 옮겨 둔 미러입니다. 이 포크는 우리 Unity 게임 프로젝트들이 함께 쓰는 pstack입니다. Windows의 Claude Code에서 쓰고, 워커 에이전트는 Orca로 띄우도록 맞춰 두었습니다.

## 이 포크 설치

```bash
npx -y skills add JEoNWS/pstack -g -a claude-code --skill '*' --copy -y
```

이 포크의 스킬을 모두 Claude Code에 사용자 단위로 설치합니다. 링크를 거는 대신 파일을 복사합니다.

## 원본과 달라진 것

backnotprop/pstack 위에 `main`에 더해 둔 것입니다.

- **Orca 워커.** `ORCA_TERMINAL_HANDLE`이 설정되어 있고 `orca --version`이 실행되면, `poteto-mode`는 코드를 쓰거나 검증하는 에이전트를 저마다 탭과 워크트리를 가진 Orca 워커로 띄웁니다. 읽기만 하는 조회는 세션 서브에이전트로 둡니다. 규칙은 [`skills/poteto-mode/harness/orca.md`](./skills/poteto-mode/harness/orca.md)에 있습니다.
- **Windows.** 설치할 도구는 영어 README의 [Requirements on Windows](./README.md#requirements-on-windows)에 있습니다. [`skills/poteto-mode/scripts/worktree-audit.sh`](./skills/poteto-mode/scripts/worktree-audit.sh)는 경로를 역슬래시로 적는 Windows 대화 기록에서도 마지막 대화 열을 채웁니다. `watch-pr` 테스트는 가짜 `gh`를 Windows에서도 실행합니다. 워크트리 정리 플레이북은 macOS 전용인 시뮬레이터 정리를 Windows와 Linux에서 건너뜁니다.
- **`create-unity-ci` 스킬.** [`/create-unity-ci`](./skills/create-unity-ci/SKILL.md)는 Unity 저장소에 `.github/workflows/ci.yml`을 씁니다. 이 워크플로는 풀 리퀘스트마다 저장소의 일반 .NET 테스트 프로젝트에 `dotnet build`와 `dotnet test`를 돌립니다. Unity 에디터 테스트는 돌리지 않습니다.
- **사람의 언어.** `poteto-mode`와 그 워커는 대화, 질문, 보고, PR 본문을 사람이 쓰는 언어로 씁니다. 커밋 메시지와 PR 제목은 영어 `type(scope): subject`로 둡니다. 규칙은 [`skills/poteto-mode/SKILL.md`](./skills/poteto-mode/SKILL.md), [`skills/poteto-mode/worker.md`](./skills/poteto-mode/worker.md), [`skills/poteto-mode/playbooks/opening-a-pr.md`](./skills/poteto-mode/playbooks/opening-a-pr.md)에 있습니다. [`unslop`](./skills/unslop/SKILL.md)은 영어가 아닌 글에 각 규칙의 뜻을 적용합니다.

## 원본 갱신 받기

이 포크를 자동으로 맞춰 주는 것은 없습니다. backnotprop/pstack은 [MIRROR.md](./MIRROR.md)에 적힌 대로 Cursor의 파일을 자기 `upstream` 브랜치에 복사하고, 그 브랜치를 자기 `main`에 병합합니다. 이 포크도 같은 `upstream` 브랜치를 둡니다. 새 변경을 받으려면 미러를 가져와서 `upstream`을 미러의 `upstream`에 맞추고, 그 병합이 이미 들어 있는 미러의 `main`을 병합합니다.

```bash
git remote add mirror https://github.com/backnotprop/pstack.git   # 한 번만
git fetch mirror
git switch main
git branch -f upstream mirror/upstream
git merge mirror/main
git push origin main upstream
```

충돌이 나면 미러와 이 포크가 같은 줄을 바꾼 것입니다. 미러의 새 뜻을 살리고 이 포크의 변경을 다시 넣습니다.

## 영어판과 더 읽을 것

이 내용의 영어판은 [README.md](./README.md#jeonwspstack-fork)에 있습니다. 그 아래에 미러의 README가 이어지고, [설치 세부](./README.md#install), [Windows 준비물](./README.md#requirements-on-windows), [스킬 목록](./README.md#skills)이 있습니다. 그다음이 Cursor의 원본 README인 [pstack](./README.md#pstack)입니다. 원본 README는 번역하지 않았습니다.
