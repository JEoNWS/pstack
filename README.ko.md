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
- **`create-unity-ci`의 PR 형식 검사.** `/create-unity-ci`가 쓰는 워크플로에는 두 번째 작업 `pr-format`이 있습니다. 이 작업은 풀 리퀘스트의 제목과 본문에 [`check_pr_format.py`](./skills/create-unity-ci/scripts/check_pr_format.py)를 돌리고, PR 형식을 어기면 실패합니다. 제목은 정해진 종류와 범위가 있는 `type(scope): subject`여야 합니다. `##` 제목은 모두 `opening-a-pr.md`의 목록에 있는 것이어야 하고 그 순서를 따라야 하며, 필수 제목은 빠지면 안 됩니다. 본문에서 코드, URL, 제목을 뺀 글자의 절반 이상이 저장소의 언어여야 합니다. 작업의 `env:`에서 `PR_LANG`이 언어를, `PR_REQUIRED_HEADINGS`가 필수 제목을 정합니다. 누가 제목이나 본문을 고치면 검사가 다시 돌아갑니다.
- **사람의 언어.** `poteto-mode`와 그 워커는 대화, 질문, 보고, PR 본문을 사람이 쓰는 언어로 씁니다. 커밋 메시지와 PR 제목은 영어 `type(scope): subject`로 둡니다. 규칙은 [`skills/poteto-mode/SKILL.md`](./skills/poteto-mode/SKILL.md), [`skills/poteto-mode/worker.md`](./skills/poteto-mode/worker.md), [`skills/poteto-mode/playbooks/opening-a-pr.md`](./skills/poteto-mode/playbooks/opening-a-pr.md)에 있습니다. [`unslop`](./skills/unslop/SKILL.md)은 영어가 아닌 글에 각 규칙의 뜻을 적용합니다.
- **이 포크의 CI.** [`.github/workflows/ci.yml`](./.github/workflows/ci.yml)은 모든 풀 리퀘스트와 `main`으로의 모든 푸시에서 돌아갑니다. `skills/poteto-mode/scripts`에서 `bun test`로 `watch-pr` 테스트를, `bun run typecheck`로 타입 검사를 돌립니다. 또 `python3 mirror-assets/codex-policy.py --check`를 돌리는데, 이것은 스킬의 Codex용 `agents/openai.yaml`이 없거나 낡았으면 실패합니다.
- **모든 PR에 검증자.** `poteto-mode`나 그 워커는 PR을 열면 코드를 쓰지 않은 검증자 하나를 띄웁니다. 검증자는 사용자가 쓰듯이 변경을 부모와 헤드에서 돌려 보고, `PASS`, `PASS+NOTES`, `FAIL` 중 하나를 PR 댓글로 남깁니다. `FAIL`이면 작성자가 브랜치를 고치고 새 검증자를 띄웁니다. 작성자는 자동 검사가 통과하고 마지막 판정이 `PASS`나 `PASS+NOTES`이면 멈춥니다. 작성자는 병합하지 않습니다. Orca에서는 검증자가 Orca 워커입니다. 규칙은 [`skills/poteto-mode/playbooks/opening-a-pr.md`](./skills/poteto-mode/playbooks/opening-a-pr.md)와 [`skills/poteto-mode/worker.md`](./skills/poteto-mode/worker.md)에 있습니다.
- **사람이 에이전트를 바로잡으면 `correct`.** 사람이 에이전트를 바로잡으면, `poteto-mode`는 그 실수를 고치는 PR에서 [`correct`](./skills/correct/SKILL.md)를 돌려 같은 실수가 다시 나지 않게 합니다. `correct` 스킬에서 `disable-model-invocation`을 뺐으므로, 에이전트가 `/correct` 없이도 스스로 시작할 수 있습니다. 이 규칙은 [`skills/poteto-mode/SKILL.md`](./skills/poteto-mode/SKILL.md)에 있습니다.
- **Codex 워커와 다른 회사 모델의 검토.** pstack 설정 파일의 `gpt-*` 모델은 Codex로 돌아갑니다. Orca에서는 `--agent codex`로([`orca.md`](./skills/poteto-mode/harness/orca.md)), 그 밖에서는 `codex exec`로 돌립니다([`claude-code.md`](./skills/poteto-mode/harness/claude-code.md)). Codex 샌드박스는 커밋도 GitHub 접속도 못 하므로, Codex 워커의 변경은 코디네이터가 커밋하고 PR을 열며, Codex 검증자의 판정도 코디네이터가 PR 코멘트로 올립니다. 검증과 리뷰는 언제나 코드를 쓴 모델과 다른 회사의 모델이 합니다. PR 검증자는 새 `verifiers` 줄에서 고르고, `interrogate`는 다른 회사의 리뷰어만 남깁니다. 규칙은 [`skills/poteto-mode/SKILL.md`](./skills/poteto-mode/SKILL.md), [`opening-a-pr.md`](./skills/poteto-mode/playbooks/opening-a-pr.md), [`interrogate`](./skills/interrogate/SKILL.md)에 있습니다.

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
