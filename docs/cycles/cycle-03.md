# 주기 03 — README에 포크 소개(영어·한국어)

## 정한 것
- README는 맨 위에 포크 소개 절만 더한다. 아래의 미러·Cursor 원본 부분은 그대로 둔다(원본 갱신과 부딪히지 않게).
- 포크 소개는 영어로 README에, 같은 내용을 한국어로 `README.ko.md`에. 원본 README 부분은 번역하지 않고 링크한다.

## 구조
| 기능 | 어디에 | 어떻게 | 테스트 (작동하는지 하나) |
| --- | --- | --- | --- |
| 1. 포크 소개 (영어·한국어) | `README.md` 맨 위(배너·후원 문단 위), `README.ko.md` (새) | README 맨 위에 한 절: 이 포크가 무엇인지(JEoNWS/pstack, backnotprop/pstack 미러의 포크, Unity 게임 공용, Orca·Windows·Claude Code), 설치 명령 `npx -y skills add JEoNWS/pstack -g -a claude-code --skill '*' --copy -y`, 원본과 달라진 것(실제로 main에 있는 것만: Orca 워커로 띄우기 `skills/poteto-mode/harness/orca.md`, Windows 준비물·스크립트 수정, `create-unity-ci` 스킬, 사람의 언어로 보고·PR 본문), 원본 갱신 받는 법(`upstream` 브랜치 + git merge), 한국어판 링크. `README.ko.md`는 같은 내용을 한국어로, 영어 README의 아래 부분(설치 세부·스킬 목록·원본 README)은 링크로. 아직 안 된 계획은 적지 않는다 | README의 포크 절과 `README.ko.md`가 같은 항목을 같은 순서로 담고, 적힌 경로·명령이 모두 실제로 있다(파일 존재, `npx skills add --help`의 옵션), 두 파일 사이 링크가 맞다. 기존 README 줄은 지워지지 않는다(`git diff`에 `-` 줄 0) |

사람 승인: 2026-12-15 「ㅇㅇ」
구조 변경: 주기 중 main이 95e5f13(PR #1~#4)으로 바뀜. 포크 소개의 「원본과 달라진 것」에 그 넷(포크 자동 시험, 모든 PR 독립 검증, 사람이 바로잡으면 `correct` 자동, `create-unity-ci`의 PR 형식 검사)을 영어·한국어 둘 다에 더한다. 사람 승인: 2026-12-15 「A 로」

## 보고
| 기능 | 결과 | 확인한 것 (명령과 실패 수) | 사람이 볼 것 |
| --- | --- | --- | --- |
| 1. 포크 소개 (영어·한국어) | 통과, 합침 (검증 1회) | `git diff --numstat`: README.md +40 −0, README.ko.md +39. 링크한 파일 8개 존재, `npx skills add --help`에 `-g -a -s --copy -y` 있음, `npx skills add JEoNWS/pstack -l` 61개. 원본 갱신 명령 6줄을 스크래치 clone에서 그대로 실행해 종료 0. 앵커 5개를 github-slugger로 계산해 의도한 제목으로 감. 영어·한국어 문장 단위 대조 | 문구 "our Unity game projects". 원본 갱신은 미러의 `main`을 합침(`upstream`만 합치면 미러 쪽 수정이 빠짐). 한국어판에만 "원본 README는 번역하지 않았습니다." 한 줄 |
| 1b. 포크 소개에 PR #1~#4 | 통과, 합침 (검증 1회) | `git diff`: README.md·README.ko.md 각 +4 −0, 「원본과 달라진 것」 안에만. 새 주장을 ci.yml, create-unity-ci SKILL.md·check_pr_format.py, opening-a-pr.md:11, worker.md:9, orca.md:13, SKILL.md:29, correct/SKILL.md와 줄 단위 대조. 링크 12개 존재. 브랜치 끝으로 `bun test` 56 통과 0 실패, `bun run typecheck` 0, `codex-policy.py --check` 0 | 한국어판이 PR 제목과 `##` 머리글을 둘 다 「제목」이라 부름(막지 않음) |
