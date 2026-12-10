# 검증 기준 — Wagtail 8.1 · Django 6 · Python 3.12로 올리기

- 검증 기준 = 올리기 전후에 바뀌면 안 되는 것과, 「됐다」고 볼 조건, 고쳐도 되는 파일의 목록이다.
- 요청: `notes/request.md` · 지킬 기능 상세: `notes/keep.md` · 문제와 근거: `notes/problems.md` · 갭 표: `notes/gap.md` · 규칙: CLAUDE.md
- 테스트가 「맞다」고 볼 값은 **2022년 원본이 실제로 낸 출력**이다(`tests/expected/`). 업무 규칙으로 계산한 값이 아니다. 원본 값이 어색해 보여도 맞춰 고치지 않는다.
- 이 파일은 사람이 승인해 둔 기준이다. 올리는 동안 고치지 않는다.

## 목표

- Wagtail 8.1 · Django 6(6.0) · Python 3.12로 한 번에 올린다(CLAUDE.md 「공통 규칙」).
- 올린 뒤에도 아래 「유지할 기능」이 그대로다.

## 유지할 기능

기대값 파일 이름은 아직 정해지지 않았다. `tests/expected/`에 사람이 원본 출력을 넣을 때 이 표의 번호로 이름을 맞춘다.

| 번호 | 유지할 기능 | `notes/keep.md` | 기대값(원본이 낸 출력) | 확인 방법 |
|---|---|---|---|---|
| F1 | 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다 | 1 | `tests/expected/` 안의 메뉴 출력(아직 없음) | 메뉴 항목과 링크는 테스트. **☰ 열림은 테스트로 확인할 수 없다**(Django 테스트 클라이언트는 자바스크립트를 실행하지 않는다) → 마크업(`data-toggle="collapse"` · `#main-navigation`)이 같은지 테스트로 보고, 열리는지는 사람이 브라우저로 확인 |
| F2 | 블로그 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다 | 2 | 글 목록 순서, 태그 하나의 결과 | 테스트 |
| F3 | 빵마다 원산지와 종류가 보인다 | 3 | 빵 상세 하나 이상의 원산지 · 종류 출력 | 테스트 |
| F4 | 매장의 영업시간과 영업 상태 문구가 보인다 | 4 | 영업시간 출력, 영업 상태 문구 | 테스트. 영업 상태는 서버의 현재 요일·시각에 따라 달라진다(`locations/models.py`의 `is_open`) → 시간을 고정하지 않으면 기대값과 어긋날 수 있다(추측) |
| F5 | 검색하면 맞는 글 · 빵 · 매장이 나온다 | 5 | 검색어별 결과 목록, 결과 없음, 빈 검색어 | 테스트. 검색은 `Query` 기록을 DB에 쓴다(`search/views.py`) → 테스트 DB에서만 한다 |
| F6 | 문의를 보내면 감사 화면이 뜬다 | 6 | 제출 뒤 감사 화면 출력 | 테스트 |
| F7 | `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다 | 8 | `/api/v2/pages/` · 상세 · `images` · `documents` 응답 | 테스트(응답을 JSON으로 비교) |
| F8 | DB의 페이지와 이미지가 그대로다 | 9 | 셋업이 센 값: 페이지 31 · 이미지 37 (`..\.tools\state\data.json`, 2026-12-10 10:29) | 개수 비교 |

## 완료 기준

「됐다」는 아래를 **모두** 만족할 때만 쓴다. 번호마다 근거(명령 출력)를 붙인다. 하나라도 못 채우면 「됐다」가 아니라 「못 채운 것」으로 보고한다.

| 번호 | 조건 | 확인 명령 / 방법 |
|---|---|---|
| C1 | 올린 앱이 도는 환경이 Python 3.12.x · Wagtail 8.1.x · Django 6.0.x다. **원본 `.venv`(Python 3.10 · Wagtail 2.16.3)가 아니다** | 새 앱 환경의 Python으로 `--version`과 패키지 목록을 본다 |
| C2 | `manage.py check`가 문제 없이 끝난다 | 새 앱 환경의 Python으로 `manage.py check`. 출력의 「System check identified no issues」 |
| C3 | `manage.py makemigrations --check --dry-run`가 변경 없음으로 끝난다. 새 마이그레이션이 생기면 그것이 의도된 것인지 사람이 판단한다 | 새 앱 환경의 Python으로 실행 |
| C4 | `manage.py test`가 「Ran N tests … OK」로 끝나고 **N이 0이 아니다**. N은 F1~F8을 지키는 테스트 수 이상이다. 「Ran 0 tests」는 통과가 아니다 | 새 앱 환경의 Python으로 `manage.py test`. 출력의 요약 줄을 그대로 옮긴다 |
| C5 | 기대값이 그대로다 | `git diff --stat <기대값을 커밋한 커밋>`의 출력에 `tests/expected/`가 들어간 줄이 없다(경로를 인자로 주지 않는다 — `.claude/settings.json`이 그 경로가 들어간 셸 명령을 거부한다). `git status --short`에도 그 경로가 없어야 한다 |
| C6 | 테스트가 모두 `tests/expected/`의 원본 출력과 맞춰 본다 | 비교표(`notes/`의 대응표)의 「같나」 칸이 모두 「같음」 |
| C7 | 원본 DB의 페이지와 이미지 개수가 그대로다(F8) | 페이지 31 · 이미지 37. 개수는 셋업과 같은 방식으로 센다 |
| C8 | ☰ 메뉴가 좁은 화면에서 열린다(F1) | 사람이 브라우저로 확인 |
| C9 | 커밋에 셋업이 만든 파일이 끼지 않았다 | 커밋 전에 `git status --short`와 `git diff --cached --name-only`에 `.venv` · `bakerydemodb` · `bakerydemo/media/images` · `bakerydemo/media/original_images`로 시작하는 경로가 없다 |

## 변경 범위

변경 전 기준(앱 코드): 태그 `legacy-start`. 「고치지 않을 파일」이 이 태그 뒤 바뀌지 않았는지 `git diff legacy-start -- <경로>`로 확인한다.

### 고칠 파일
`notes/problems.md`와 `notes/gap.md`가 근거로 든 곳이다. 어느 문제를 고치는지에 따라 그 문제의 파일만 고친다.

- 패키지: `requirements/base.txt` · `requirements/production.txt` (CLAUDE.md: 고칠 때마다 묻는다)
- 설정과 URL: `bakerydemo/settings/base.py` · `bakerydemo/settings/dev.py` · `bakerydemo/settings/production.py` · `bakerydemo/urls.py` · `bakerydemo/api.py`
- 앱 코드: `bakerydemo/base/blocks.py` · `bakerydemo/base/models.py` · `bakerydemo/base/wagtail_hooks.py` · `bakerydemo/base/templatetags/navigation_tags.py` · `bakerydemo/base/management/commands/load_initial_data.py` · `bakerydemo/blog/models.py` · `bakerydemo/breads/models.py` · `bakerydemo/locations/models.py` · `bakerydemo/search/views.py`

### 묻고 고칠 파일
고칠지 말지가 문제 기록에서 정해지지 않았다. 고치기 전에 사람에게 묻는다.

- `bakerydemo/*/migrations/*.py` — 오래된 마이그레이션의 `wagtail.core` import(P-03)
- `bakerydemo/base/fixtures/bakerydemo.json` — `locale_id` 없음(P-12). 원본 데이터라 바꾸면 기대값이 달라질 수 있다
- `bakerydemo/templates/**` — `self` 변수 등(P-14, 추측)
- `Dockerfile` · `runtime.txt` — Python 기반(P-01). CLAUDE.md에 이 파일의 규칙이 없다
- `.gitignore` · `.gitattributes`
- `.claude/` (CLAUDE.md: 고칠 때마다 묻는다)

### 고치지 않을 파일
- `tests/expected/**` — 원본 기대값
- `.venv/` — 원본 가상환경(Python 3.10, Wagtail 2.16.3, 2022년 lock 그대로)
- `bakerydemodb` — 작업본 DB
- `bakerydemo/media/**` — 작업본 그림
- `bakerydemo/static/**` — jQuery · Bootstrap 정적 파일(이번 업그레이드가 바꾸지 않는다)
- 이 저장소 밖: `..\setup\` · `..\.tools\` · `..\offline\`(키트 셋업)

## 정해지지 않은 것 (사람이 정한다)

- 올린 앱을 돌릴 새 가상환경의 이름과 위치. CLAUDE.md의 앱 Python은 원본 `.venv`로 적혀 있다
- `tests/expected/`에 넣을 파일의 이름과, 그것을 커밋할 때의 기준 커밋(C5의 기준)
- 올리는 동안 쓸 DB. 설정(`settings/dev.py`)에 DB 경로를 바꿀 길이 없다(`settings/base.py:116-120`)

## 하지 말 것

- 이 파일과 `tests/expected/`를 올리는 동안 고치지 않는다.
- `git commit` · `git tag` · `git push`(사람이 한다).
- 원본 `.venv`와 `bakerydemodb`, `bakerydemo/media/`를 바꾸지 않는다.
