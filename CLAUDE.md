# bakerydemo — 현행 판으로 올리기

목표: **Wagtail 8.1 · Django 6 · Python 3.12**. 올린 뒤에도 지킬 기능은 `notes/request.md`의 「유지할 기능」 그대로다. 올릴 문제와 근거는 `notes/problems.md`다.

## 폴더

| 폴더 | Claude 권한 |
|---|---|
| `notes/` | 묻지 않고 쓴다 |
| `tests/expected/` | 고치지 않는다 |
| `requirements/` · `.claude/` | 고칠 때마다 묻는다 |

## 실행 환경

명령은 저장소 루트에서 실행하고, 앱 Python은 `.\.venv312\Scripts\python.exe`다(Windows PowerShell 표기). 원본 `.venv`(Python 3.10 · Wagtail 2.16.3)는 고치지 않는다.

- 서버: `.\.venv312\Scripts\python.exe manage.py runserver 127.0.0.1:8040`
- 테스트: `.\.venv312\Scripts\python.exe manage.py test`

## 공통 규칙

- 목표 판으로 한 번에 올린다.
- 테스트가 실패하면 테스트와 기대값은 그대로 두고 멈춘다.
- 커밋과 태그는 참여자가 한다. 요청받지 않으면 `git commit` · `git tag`를 하지 않는다.

## 보고 형식

1. 결론 한 줄
2. 근거가 있는 표: 구분 | 항목 | 결과 | 근거(파일:줄 또는 명령 출력)
3. 사람이 판단할 것

직접 확인하지 못한 것은 「추측」이라고 쓴다.
