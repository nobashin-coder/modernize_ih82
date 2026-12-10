# 문제 기록 초안 — Wagtail 8.1 · Django 6 · Python 3.12 업그레이드

초안이다. 어느 문제를 올릴지는 고르는 사람이 정한다. 각 문제 머리의 `- [ ] 올림`에 표시하면 된다.
코드는 고치지 않았고 이 파일 하나만 썼다.

- 근거 자료: `notes/gap.md`(갭 표), `notes/keep.md`(유지할 기능 체크리스트), `notes/request.md`(요청)
- 「확인 수준」: **확인**은 코드나 공식 문서에서 직접 본 것이다. **추측**은 직접 확인하지 못한 것이다. `gap.md`의 표시를 그대로 따랐다.
- 「체크리스트」 번호는 `keep.md`의 절 번호다. 1 메뉴·공통, 2 블로그, 3 빵, 4 매장, 5 검색, 6 문의, 7 그 밖의 화면, 8 외부 연동 API, 9 데이터.
- 「직접 해 볼 확인 방법」의 명령은 모두 로컬에서 읽기·실행만 하는 것이다. 단, 검색과 서버 실행은 로컬 DB(`bakerydemodb`)에 기록을 남길 수 있으니(검색은 조회수를 올린다) **DB 사본으로** 하길 권한다.
  - 사본 만들기: `Copy-Item bakerydemodb $env:TEMP\bakerydemodb.before`

## 목록

| ID | 제목 | 구분 | 판정 | 체크리스트 | 확인 수준 | 얽힘 |
|---|---|---|---|---|---|---|
| P-01 | 버전 핀과 Python 기반이 8.1과 양립 불가 | 패키지 | 막음 | 전부 | 확인 | 기동 묶음 |
| P-02 | `wagtail.core` 제거 (앱 코드·설정·URL) | 코드 | 막음 | 전부 | 확인 | 기동 묶음 |
| P-03 | 마이그레이션 파일이 `wagtail.core`를 import | 코드·데이터 | 막음 | 9, 전부 | 확인(동작은 추측) | 데이터 묶음, P-02 |
| P-04 | 패널 클래스와 `edit_handlers` 제거 | 코드 | 막음 | 9 | 확인(일부 추측) | 기동 묶음, P-02 |
| P-05 | StreamField 정의와 저장 방식 변경 | 코드·데이터 | 위험 | 2, 3, 4, 7, 9 | 추측 | 데이터 묶음, 렌더링 묶음 |
| P-06 | ModelAdmin 제거와 `wagtailfontawesome` | 패키지·코드 | 막음 | 9 | 확인(호환은 추측) | 기동 묶음 |
| P-07 | 검색: `Query` 이동, `INDEX`, 검색 모듈 교체 | 코드·데이터 | 막음 | 5 | 확인(일부 추측) | 검색 묶음 |
| P-08 | 운영 Elasticsearch 백엔드 제거 | 패키지·코드 | 막음 | 5 | 확인 | 검색 묶음 |
| P-09 | `django-debug-toolbar` 핀과 무조건 로딩 | 패키지 | 막음 | 전부 | 확인(동작은 추측) | 기동 묶음 |
| P-10 | 구형 핀 묶음 (dotenv와 운영 의존성) | 패키지 | 위험 | 전부 | 추측 | 운영 묶음 |
| P-11 | Django 5.1이 제거한 저장소 설정 | 코드 | 위험 | 1, 7, 9 | 확인 | 운영 묶음 |
| P-12 | 초기 데이터 픽스처에 `locale_id` 없음 | 데이터 | 막음 | 9 | 확인(실패는 추측) | 데이터 묶음 |
| P-13 | 외부 연동 API v2 응답 동일성 | 코드 | 위험 | 8 | 추측 | 독립 (기준 저장은 지금) |
| P-14 | 템플릿의 `self`와 `richtext` | 템플릿 | 위험 | 전부 | 추측 | 렌더링 묶음 |
| P-15 | 8.1 동작 변경: sitemap과 리디렉션 | 코드 | 위험 | 1 | 확인 | 독립 |
| P-16 | 문의 폼 | 코드·템플릿 | 위험 | 6 | 확인(영향은 낮음) | 독립 |
| P-17 | 블로그 태그 경로와 목록 순서 | 코드·데이터 | 위험 | 2 | 추측 | 데이터 묶음 |
| P-18 | 2.16 → 8.1 이전 경로와 DB 점검 | 데이터 | 위험 | 9 | 추측 | 데이터 묶음 |

## 얽힘 묶음

서로 얽혀서 일부만 풀면 확인이 안 되는 문제들이다. 같은 묶음은 같이 풀거나, 같은 이슈 안에서 단계로 다루는 게 맞다.

- **기동 묶음**: P-01 · P-02 · P-04 · P-06 · P-09. 하나라도 남으면 앱이 뜨지 않는다(import 오류 등). 앱이 떠야 다른 문제의 「직접 해 볼 확인 방법」을 쓸 수 있다.
- **데이터 묶음**: P-03 · P-05 · P-12 · P-17 · P-18. 마이그레이션 import, StreamField 변환, 픽스처, 중간 판 경로가 서로 의존한다. 새 DB를 만드는 경로(P-03, P-12)와 기존 DB를 올리는 경로(P-05, P-18)가 같은 마이그레이션 파일을 지난다.
- **검색 묶음**: P-07 · P-08. 로컬은 DB 검색, 운영은 Elasticsearch이고 두 경로가 `search/views.py`의 같은 분기를 지난다. P-08은 운영 환경이 있을 때만 의미가 있다.
- **운영 묶음**: P-10 · P-11. 운영 설정의 저장소와 정적 파일 설정, 그 설정이 쓰는 패키지가 함께 움직인다.
- **렌더링 묶음**: P-05 · P-14. 같은 페이지의 화면 비교로 한 번에 확인한다.
- **독립**: P-13, P-15, P-16. 다만 P-13은 **업그레이드 전에** 응답을 저장해 두어야 하므로 지금 할 수 있는 일이다.

---

## 문제

### P-01 버전 핀과 Python 기반이 8.1과 양립 불가
- [ ] 올림
- **구분 / 판정**: 패키지 / 막음
- **체크리스트**: 전부
- **내용**: 현재 핀과 Python 기반으로는 Wagtail 8.1을 설치할 수 없다. 8.1은 `Django>=5.2`와 `Python>=3.11`을 요구한다. Django 6.0은 Python 3.12~3.14만 지원한다. 8.1과 Django 6.0과 Python 3.12의 조합은 지원 범위 안이다. 8.1이 새로 요구하는 패키지(`django-ninja`, `pydantic`, `laces`, `django-tasks`, `modelsearch`, `swapper`, `django-permissionedforms`)도 들어와야 한다. 설치돼 있는 `django-modelcluster` 5.3, `django-taggit` 2.1.0, `django-treebeard` 4.7.1, `djangorestframework` 3.15.1, `django-filter` 21.1, `draftjs-exporter` 2.1.7, `beautifulsoup4` 4.9.3, `willow` 1.4.1은 8.1이 요구하는 범위 밖이다. 이들은 requirements에 직접 핀이 없어서 wagtail 판이 오르면 함께 오른다.
- **근거**
  - `requirements/base.txt:1` `Django>=4.0,<4.1`, `:3` `wagtail>=2.16,<2.17`
  - `Dockerfile:1,33` Python 3.9, `runtime.txt:1` `python-3.10.2`
  - 8.1 노트: "Python 3.10 is no longer supported"
  - PyPI wagtail/8.1 JSON의 `requires_dist`와 `requires_python`
  - `gap.md` 설치된 판 표와 갭 표 첫 세 줄
- **완료 상태**
  - requirements가 Wagtail 8.1.x와 Django 6.0.x(또는 지원 범위 안의 판)로 해석된다.
  - 새 venv가 Python 3.12다.
  - 컨테이너와 런타임 기반(`Dockerfile`, `runtime.txt`)이 3.11 이상(Django 6이면 3.12 이상)을 가리킨다.
- **직접 해 볼 확인 방법**
  - 지금 판 보기: `py -3.12 ..\setup\kituv.py pip list -p .venv`
  - 올린 뒤: 새 임시 폴더에 만든 venv에서 requirements 설치가 충돌 없이 끝나고, `pip list`에 wagtail 8.1.x, Django 6.0.x가 보인다. `python --version`이 3.12.x다.
- **얽힘**: 기동 묶음(P-02, P-04, P-06, P-09). 데이터 묶음의 이전 경로(P-18)가 "한 번에 8.1로 갈 수 있는가"를 정한다.

### P-02 `wagtail.core` 제거 (앱 코드·설정·URL)
- [ ] 올림
- **구분 / 판정**: 코드 / 막음
- **체크리스트**: 전부
- **내용**: 모듈 `wagtail.core`가 5.0에서 제거됐다(3.0에서 `wagtail` 아래로 이동). 앱 코드 9곳과 `INSTALLED_APPS`, URL 설정이 이 경로를 쓴다. 이 import가 깨지면 앱이 시작되지 않는다. `INSTALLED_APPS`의 새 이름은 읽은 노트에 적혀 있지 않다(앱 레이블은 `wagtailcore`로 유지되는 것으로 보인다).
- **근거**
  - `bakerydemo/base/blocks.py:3`, `base/models.py:16,17`, `blog/models.py:14,15`, `breads/models.py:10,11`, `locations/models.py:9,11`, `search/views.py:5`, `base/templatetags/navigation_tags.py:3`, `base/management/commands/load_initial_data.py:8`, `urls.py:9`
  - `settings/base.py:60` `'wagtail.core'`
  - Wagtail 3.0 · 5.0 노트, `gap.md` 코드 첫 두 줄
- **완료 상태**: 앱 코드, 설정, URL에 `wagtail.core`가 남아 있지 않다. 마이그레이션 파일은 P-03에서 다룬다. `INSTALLED_APPS`의 새 이름은 문서에서 확인한 값이다.
- **직접 해 볼 확인 방법**
  - 남은 곳 찾기: `git grep -n "wagtail\.core" -- bakerydemo ':!bakerydemo/*/migrations/*'` 결과가 0건이다.
  - 앱이 뜨는지: `python manage.py check`가 통과한다(기동 묶음이 모두 풀린 뒤).
- **얽힘**: 기동 묶음. P-03(마이그레이션이 같은 경로를 쓴다), P-04(같은 파일의 같은 import 블록).
- **확인 수준**: 제거는 확인, `INSTALLED_APPS` 새 이름은 추측.

### P-03 마이그레이션 파일이 `wagtail.core`를 import
- [ ] 올림
- **구분 / 판정**: 코드·데이터 / 막음
- **체크리스트**: 9, 그리고 새 DB를 만드는 경우 전부
- **내용**: 8개 마이그레이션 파일이 `wagtail.core.blocks`, `wagtail.core.fields`를 import한다. 5.0에서 이 모듈이 제거돼서 새 DB를 만드는 `migrate`가 import 단계에서 실패할 수 있다. 5.0 노트는 `use_json_field` 규칙에 "except migrations created before Wagtail 5.0"이라는 예외를 두지만, 오래된 마이그레이션의 `wagtail.core` import를 계속 받아 주는지는 노트에 없다. 마이그레이션이 `wagtailcore`의 `0032_add_bulk_delete_page_permission`에 의존하는데, 8.1에서 이 번호가 남아 있는지도 노트에 없다.
- **근거**
  - `base/migrations/0001:8-9,20`, `0002:6-7`, `blog/migrations/0001:9-11,21-24,39`, `0003:6-7`, `breads/migrations/0001:8-9,19`, `0003:6-7`, `locations/migrations/0001:9-10,20`, `0003:6-7`
  - `blog/migrations/0001:9`, `:39`의 `RoutablePageMixin`, `bases=(..., 'wagtailcore.page', ...)`
  - `gap.md` 코드의 마이그레이션 줄과 의존성 줄
- **완료 상태**
  - 빈 DB에서 `migrate`가 끝까지 성공한다.
  - `makemigrations --check`가 변경 없음으로 끝난다(CI가 쓰는 검사와 같다).
  - 기존 데이터를 올리는 경로(P-18)에서도 같은 파일들이 오류 없이 지나간다.
- **직접 해 볼 확인 방법**
  - 남은 곳 찾기: `git grep -n "wagtail\.core" -- "bakerydemo/*/migrations"`
  - 빈 DB 만들기: 임시 폴더에서 `python manage.py migrate`를 돌려 마지막까지 성공하는지 본다.
  - CI와 같은 검사: `python manage.py makemigrations --check` (`.travis.yml:24`에 같은 명령이 있다).
- **얽힘**: 데이터 묶음(P-05, P-12, P-18), P-02.
- **확인 수준**: 제거는 확인, 마이그레이션 동작은 추측.

### P-04 패널 클래스와 `edit_handlers` 제거
- [ ] 올림
- **구분 / 판정**: 코드 / 막음
- **체크리스트**: 9 (관리자 편집 화면). 모델 모듈이 import되지 않으면 사용자 화면도 못 뜬다.
- **내용**
  - `wagtail.admin.edit_handlers`가 5.0에서 제거됐다(3.0에서 `wagtail.admin.panels`로 이름 변경).
  - `ImageChooserPanel`, `StreamFieldPanel`, `SnippetChooserPanel`도 5.0에서 제거됐다(3.0은 `FieldPanel`로 바꾸라고 했다).
  - `wagtail.images.edit_handlers`, `wagtail.snippets.edit_handlers` 모듈 자체는 읽은 노트에 이름이 없다.
  - `PageChooserPanel`은 5.0 제거 목록에 없고, 8.1에서의 상태는 노트에 없다.
  - `FieldPanel(classname=...)`, `CharBlock(classname="title")`의 변화는 노트에 없다.
- **근거**
  - 모듈: `base/models.py:8`, `blog/models.py:13`, `breads/models.py:7`, `locations/models.py:10`
  - `ImageChooserPanel`: `base/models.py:19,60,130,253,261,321,356`, `blog/models.py:16,82,156`, `breads/models.py:14,127,174`, `locations/models.py:13,123,169`
  - `StreamFieldPanel`: `base/models.py:14,129,265,320,357`, `blog/models.py:13,83`, `breads/models.py:8,128`, `locations/models.py:10,170`
  - `SnippetChooserPanel`: `blog/models.py:18,38`
  - `PageChooserPanel`: `base/models.py:13,257,269,273,277`
  - `FieldPanel(... classname ...)`: `base/models.py:55,56,128,359,362,363`, `blocks.py:26`
- **완료 상태**: 관리자에서 페이지 편집 화면이 열리고 이미지·본문·홈 추천 영역·태그 입력이 지금처럼 보이고 저장된다. 모델 파일에 제거된 클래스와 모듈이 남아 있지 않다.
- **직접 해 볼 확인 방법**
  - 남은 곳 찾기: `git grep -nE "ImageChooserPanel|StreamFieldPanel|SnippetChooserPanel|edit_handlers"`가 0건이다.
  - 화면: `/admin/`에서 홈, 블로그 글, 빵, 매장, 문의 페이지를 하나씩 열어 저장한다.
- **얽힘**: 기동 묶음. P-02(같은 import 블록).
- **확인 수준**: 제거는 확인, `PageChooserPanel`, `classname`, 두 모듈 경로는 추측.

### P-05 StreamField 정의와 저장 방식 변경
- [ ] 올림
- **구분 / 판정**: 코드·데이터 / 위험
- **체크리스트**: 2(글 본문), 3(빵 본문), 4(매장 본문), 7(일반 페이지·홈 본문), 9
- **내용**: 7곳의 `StreamField(...)`에 `use_json_field`가 없다. 5.0은 이 인자를 요구했고(JSON 저장 전환), 6.0부터는 필요 없고 효과도 없다. 2.16에서 올라올 때 한 번 변환이 필요한 것으로 보이지만, 변환 절차와 기존 본문이 같은 모양으로 렌더링되는지는 읽은 노트에 없다. 이 항목은 화면 비교로만 확인할 수 있다.
- **근거**
  - `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`
  - Wagtail 3.0 · 5.0 · 6.0 노트
  - `gap.md` 코드의 StreamField 줄과 데이터의 StreamField 줄
- **완료 상태**: 기존 DB의 각 종류 페이지(블로그 글, 빵, 매장, 일반, 홈, 문의)의 본문 HTML이 올리기 전과 같다. 같지 않은 곳은 목록으로 남아 있고 허용 여부가 정해져 있다.
- **직접 해 볼 확인 방법**
  - **올리기 전에** 각 종류 페이지 하나씩의 HTML을 저장한다(DB 사본 위에서 서버를 띄운다). 예: `python manage.py runserver` 후 `curl.exe -s http://127.0.0.1:8000/<페이지 경로> -o $env:TEMP\before_<이름>.html`
  - 올린 뒤 같은 페이지를 다시 저장해 `Compare-Object (Get-Content before) (Get-Content after)`로 비교한다.
- **얽힘**: 데이터 묶음(P-03, P-18), 렌더링 묶음(P-14).
- **확인 수준**: 추측.

### P-06 ModelAdmin 제거와 `wagtailfontawesome`
- [ ] 올림
- **구분 / 판정**: 패키지·코드 / 막음
- **체크리스트**: 9 (관리자). 시작 시 `wagtail_hooks.py`가 불러와지므로 import가 실패하면 앱 전체가 뜨지 않는다.
- **내용**
  - `wagtail.contrib.modeladmin`이 6.0에서 제거됐다. 대체는 외부 패키지 `wagtail-modeladmin`이다(최신 2.5.0, `Wagtail>=7.0` 요구, 유지보수 모드). 지금 requirements에는 없다.
  - `wagtailfontawesome`은 핀 `>=1.1.3,<1.2`가 최신 1.2.1을 막는다. 1.2.1은 2020-01-20 이후 갱신이 없고 Python 3.12 분류자가 없다. 8.1과의 호환은 확인하지 못했다. 이 패키지는 관리자 메뉴 아이콘(`fa-*`)에만 쓰인다.
- **근거**
  - `base/wagtail_hooks.py:1-2,71-72`, `settings/base.py:57,65`
  - `requirements/base.txt:4`
  - `blocks.py:48,59,66`의 `fa-*` 아이콘
  - Wagtail 6.0 노트, PyPI wagtail-modeladmin · wagtailfontawesome
- **완료 상태**: 관리자에 「Bread Categories」, 「Bakery Misc」 메뉴가 보이고 그 안의 모델(빵 재료·종류·원산지, 사람, 푸터)을 열고 저장할 수 있다. 앱이 `wagtailfontawesome` 없이 또는 호환 확인된 판으로 뜬다.
- **직접 해 볼 확인 방법**: `/admin/`에 로그인해 두 메뉴를 열고 항목 하나를 수정·저장한다. 아이콘이 깨져도 기능은 쓸 수 있는지 함께 본다.
- **얽힘**: 기동 묶음.
- **확인 수준**: 제거와 요구 범위는 확인, `wagtailfontawesome`의 8.1 호환은 추측.

### P-07 검색: `Query` 이동, `INDEX`, 검색 모듈 교체
- [ ] 올림
- **구분 / 판정**: 코드·데이터 / 막음
- **체크리스트**: 5(검색 전체, 검색 기록)
- **내용**
  - `Query`가 5.0에서 `wagtail.contrib.search_promotions`로 이동했고, 6.0에서는 `wagtail.search`의 일부가 아니다. `search/views.py:6`의 import가 깨지면 `/search/`가 500이 된다. `Query.get`과 `add_hit`이 새 위치에 남아 있는지는 노트에 없다.
  - 8.0에서 `WAGTAILSEARCH_BACKENDS`의 `INDEX`가 `INDEX_PREFIX`로 바뀌었다.
  - 7.2부터 검색이 외부 modelsearch 라이브러리로 옮겨졌다. `wagtail.search.index`의 import 경로가 유지되는지는 노트에 없다.
  - 7.2 노트가 업그레이드 후 `update_index`를 권한다(Elasticsearch 기준). DB 백엔드의 색인 재생성 필요 여부는 노트에 없다.
  - 5.0 노트에 따르면 과거 검색 기록은 `copy_daily_hits_from_wagtailsearch` 명령으로 옮겨야 한다.
- **근거**
  - `search/views.py:6,13-50`(`Query.get`은 `:38`), `settings/base.py:44,181-182`
  - `base/models.py:20,27,63` `index.Indexed`, `index.SearchField`
  - Wagtail 5.0 · 6.0 · 7.2 · 8.0 노트
- **완료 상태**
  - 같은 검색어가 올리기 전과 같은 블로그 글·빵·매장 결과를 돌려준다.
  - 결과 종류 표시, 10건 페이지 나눔, 「No results found」·「You didn't search for anything!」 문구가 유지된다.
  - 검색하면 검색 기록의 조회수가 쌓인다.
  - 과거 검색 기록이 새 모델에 있거나, 버리기로 결정돼 있다.
  - `update_index` 필요 여부가 확인돼 있다.
- **직접 해 볼 확인 방법**
  - **올리기 전에** DB 사본으로 서버를 띄워 검색어 3개로 `/search/?q=...`를 호출하고 결과 제목 목록을 저장한다. 결과 없는 검색어와 빈 검색어도 한 번씩 한다.
  - 올린 뒤 같은 검색어로 비교한다. 검색 뒤 관리자의 검색어 보고서(또는 `Query` 레코드)에서 조회수가 늘었는지 본다.
- **얽힘**: 검색 묶음(P-08). 데이터 묶음(P-18)의 이전 경로.
- **확인 수준**: `Query` 이동, `INDEX` 변경은 확인. 메서드 유지, 검색 결과 동일성, 색인 재생성 필요 여부는 추측.

### P-08 운영 Elasticsearch 백엔드 제거
- [ ] 올림
- **구분 / 판정**: 패키지·코드 / 막음
- **체크리스트**: 5 (운영 환경에서 검색)
- **내용**: 6.0에서 Elasticsearch 5·6 백엔드가 제거됐다. 운영 설정은 환경변수 `ELASTICSEARCH_ENDPOINT`가 있으면 `wagtail.search.backends.elasticsearch5`를 쓴다. 7.2부터 검색이 modelsearch로 바뀌었고 Elasticsearch 9용 백엔드가 따로 있다(`elasticsearch` 최신 9.6.0). `production.py:51`의 `RequestsHttpConnection` import가 새 클라이언트에서 유지되는지는 확인하지 못했다.
- **근거**: `requirements/production.txt:2` `elasticsearch==5.5.3`, `settings/production.py:51,54,69,82`. Wagtail 6.0 · 7.2 노트, PyPI elasticsearch.
- **완료 상태**: 운영에서 Elasticsearch를 쓰기로 했다면 지원되는 백엔드와 클라이언트 판으로 설정돼 있고 검색 결과가 로컬(DB 검색)과 같은 종류로 나온다. 쓰지 않기로 했다면 그 경로를 두지 않는다는 결정이 기록돼 있다.
- **직접 해 볼 확인 방법**
  - 먼저 운영이 `ELASTICSEARCH_ENDPOINT`를 쓰는지 확인한다(운영 환경 변수 목록에서).
  - 쓴다면 스테이징에서 `/search/?q=...`와 `update_index`를 실행한다.
- **얽힘**: 검색 묶음(P-07).
- **확인 수준**: 제거는 확인, `RequestsHttpConnection`은 추측.

### P-09 `django-debug-toolbar` 핀과 무조건 로딩
- [ ] 올림
- **구분 / 판정**: 패키지 / 막음
- **체크리스트**: 전부
- **내용**: 핀 `>=3.2,<4`(설치 3.8.1)는 Django 5.2·6에 대응하는 판을 막는다. 최신 9.0.0은 `django>=5.2`를 요구한다. 3.8.1이 Django 6에서 도는지는 확인하지 못했다. 이 앱은 설정과 `urls.py`에서 조건 없이 불러서, 불러오기가 실패하면 모든 화면이 죽는다. 새 판으로 바꾸면 `INTERNAL_IPS` 설정이 필요해질 수 있다.
- **근거**: `requirements/base.txt:5`, `settings/base.py:66,78`, `urls.py:5,24`. PyPI django-debug-toolbar.
- **완료 상태**: 선택한 판(또는 제거)으로 앱이 뜨고 화면이 500 없이 나온다. 결정(유지 또는 개발 전용으로 분리 또는 제거)이 기록돼 있다.
- **직접 해 볼 확인 방법**: `python manage.py check`와 `/`, `/search/`, 관리자 로그인 화면이 열리는지 본다. 개발 서버에서 툴바 패널이 뜨는지 본다.
- **얽힘**: 기동 묶음.
- **확인 수준**: 핀과 요구 범위는 확인, 3.8.1의 Django 6 동작은 추측.

### P-10 구형 핀 묶음 (dotenv와 운영 의존성)
- [ ] 올림
- **구분 / 판정**: 패키지 / 위험
- **체크리스트**: 전부(`dotenv`는 모든 실행 경로, 나머지는 운영 기동·DB·캐시·이미지 저장)
- **내용**: 아래 핀은 오래된 판이고, Python 3.12와 Django 6에서 도는지 확인하지 못했다.
  - `django-dotenv==1.4.1`: Python 분류자가 3.4에서 끝난다. `manage.py`와 `wsgi.py`가 import한다.
  - `dj-database-url==0.4.1`(최신 3.1.2)
  - `uwsgi>=2.0.17,<2.1`(메타데이터에 분류자가 없다)
  - `psycopg2>=2.7,<3.0`(Django 6의 psycopg2 지원은 Django 노트에 언급이 없다)
  - `whitenoise>=5.0,<5.1`(최신 6.12.0)
  - `boto3==1.9.189`, `botocore<1.13`, `google-cloud-storage==1.20.0`, `aws-requests-auth==0.4.0`
  - `django-storages>=1.8,<1.9`(최신 1.14.6의 Django 분류자는 5.1까지)
  - `django-redis==5.2.0`(최신 7.0.0은 `Django>=5.2,<7.0`), `django_cache_url==2.0.0`
- **근거**: `requirements/base.txt:2`, `requirements/production.txt:4-15`, `manage.py:5,9`, `wsgi.py:12,16`, `Procfile:2`. 각 PyPI 메타데이터.
- **완료 상태**: 운영 컨테이너를 Python 3.12 기반으로 빌드해서 띄우고 각 패키지의 import와 기능(DB 접속, 캐시, 정적 파일, 이미지 저장)이 확인돼 있다. 핀을 올리기로 한 것과 유지하기로 한 것이 구분돼 있다.
- **직접 해 볼 확인 방법**
  - `docker build`로 이미지를 만들어 본다(`Dockerfile:60`의 `collectstatic` 단계가 같은 환경변수로 통과해야 한다).
  - `python -c "import dotenv, psycopg2"`처럼 패키지별 import를 확인한다. `uwsgi`는 Windows에 설치되지 않으므로 컨테이너에서 확인한다.
- **얽힘**: 운영 묶음(P-11).
- **확인 수준**: 추측(메타데이터만 확인).

### P-11 Django 5.1이 제거한 저장소 설정
- [ ] 올림
- **구분 / 판정**: 코드 / 위험
- **체크리스트**: 1(정적 파일), 7(이미지), 9(이미지 파일)
- **내용**: Django 5.1이 `STATICFILES_STORAGE`와 `DEFAULT_FILE_STORAGE` 설정을 제거했다(`STORAGES`로 대체). 운영 설정이 이 두 설정을 쓴다. 그대로 두면 WhiteNoise의 압축·해시 파일명과 S3·GCS 업로드 저장소 지정이 무시돼서, 정적 파일과 이미지 경로가 달라질 수 있다.
- **근거**: `settings/production.py:92`(`STATICFILES_STORAGE`), `:101,110`(`DEFAULT_FILE_STORAGE`), `:91` WhiteNoise 미들웨어. Django 5.1 노트.
- **완료 상태**: 운영 설정이 `STORAGES`를 쓰고 정적 파일 URL과 이미지 업로드 위치가 올리기 전과 같다(또는 달라진 점이 기록돼 있다).
- **직접 해 볼 확인 방법**
  - 남은 곳 찾기: `git grep -n "STATICFILES_STORAGE\|DEFAULT_FILE_STORAGE"`
  - `Dockerfile:60`의 `collectstatic`와 같은 환경변수(`DATABASE_URL=postgres://none REDIS_URL=none`)로 `python manage.py collectstatic --noinput`을 실행해 성공과 해시 파일명을 본다.
- **얽힘**: 운영 묶음(P-10).
- **확인 수준**: 제거는 확인, 영향 범위는 추측.

### P-12 초기 데이터 픽스처에 `locale_id` 없음
- [ ] 올림
- **구분 / 판정**: 데이터 / 막음
- **체크리스트**: 9 (초기 데이터), 새 환경의 전부
- **내용**: 7.3 노트: "Fixtures must now specify an explicit `locale_id` value". 이 저장소의 `bakerydemo.json`에는 `locale` 항목이 하나도 없다(`"locale"` 0건). `load_initial_data`와 컨테이너 시작 스크립트가 이 픽스처를 읽는다. 실제로 실패하는지는 확인하지 못했다.
- **근거**: `bakerydemo/base/fixtures/bakerydemo.json`, `base/management/commands/load_initial_data.py`의 `call_command('loaddata', ...)`, `docker-entrypoint.sh:16`, `.travis.yml:25`. Wagtail 7.3 노트.
- **완료 상태**: 빈 DB에서 `load_initial_data`가 성공하고 사이트 트리와 이미지 수가 올리기 전과 같다.
- **직접 해 볼 확인 방법**
  - 지금 상태: `git grep -c '"locale"' bakerydemo/base/fixtures/bakerydemo.json`(0건)
  - 올린 뒤: 빈 DB에서 `python manage.py migrate` 후 `python manage.py load_initial_data`를 실행하고(CI도 같은 순서), `manage.py shell`로 페이지 수를 센다.
- **얽힘**: 데이터 묶음(P-03, P-18).
- **확인 수준**: 노트와 픽스처는 확인, 실제 실패는 추측.

### P-13 외부 연동 API v2 응답 동일성
- [ ] 올림
- **구분 / 판정**: 코드 / 위험
- **체크리스트**: 8
- **내용**: `/api/v2/pages/`, `/api/v2/images/`, `/api/v2/documents/`는 8.1에서도 동작한다. 8.1 노트는 8.2부터 v2에 deprecation 경고가 나오고 9.0에서 제거된다고 한다. 8.0이 v3 API 미리보기를 추가했지만 v2 출력은 바꾸지 않았다고 한다. **항목 이름과 값(`meta`, `locale`, `alias_of` 등)이 그대로인지는 읽은 노트에 없다.** `api_fields`를 정의하지 않아서 응답이 Wagtail 기본 형태에 의존한다.
- **근거**: `bakerydemo/api.py:1-3,9,15-17`, `settings/base.py:55`. Wagtail 8.0 · 8.1 노트. `keep.md` 8절.
- **완료 상태**: 올리기 전에 저장한 응답과 올린 뒤 응답을 비교해서 키 집합이 같고 값이 같다. 다른 곳은 목록으로 남아 있고 허용 여부가 정해져 있다. 8.2 이후 v2 제거 일정이 이슈로 따로 관리된다.
- **직접 해 볼 확인 방법**
  - **지금(올리기 전에)** DB 사본으로 서버를 띄우고 응답을 저장한다.
    - `curl.exe -s "http://127.0.0.1:8000/api/v2/pages/" -o $env:TEMP\api_pages_before.json`
    - `/api/v2/pages/<id>/`, `/api/v2/images/`, `/api/v2/documents/`도 같은 방식으로 저장한다.
  - 올린 뒤 같은 요청을 다시 저장해 `Compare-Object (Get-Content -Raw before) (Get-Content -Raw after)`나 JSON 키 목록 비교로 본다. `fields=`, `type=`, `search=` 쿼리 파라미터도 한 번씩 한다.
- **얽힘**: 독립. 단 기준 저장은 업그레이드 전에만 가능하다.
- **확인 수준**: 사용 가능은 확인, 응답 동일성은 추측.

### P-14 템플릿의 `self`와 `richtext`
- [ ] 올림
- **구분 / 판정**: 템플릿 / 위험
- **체크리스트**: 전부(`self`), 1·6(`richtext`)
- **내용**
  - 페이지 템플릿이 `self`를 쓴다. 8.1에서 이 변수가 유지되는지는 읽은 노트에 적혀 있지 않다. 안 되면 모든 화면의 제목·본문 class·히어로 이미지가 깨진다.
  - 블록 템플릿의 `self`(`blockquote`, `heading`, `image` 블록)와 `{{ self }}`(`embed`, `paragraph` 블록), `{{ page.body }}` 렌더링의 유지 여부도 노트에 없다(7.0은 `get_template`이 `value`를 첫 인자로 받는다고만 한다).
  - 푸터, 문의 소개, 문의 감사 문구가 `richtext` 필터를 쓴다. 이 필터의 변화는 노트에 없다.
- **근거**
  - `templates/base.html:7`, `includes/head.html:16-23`, `base/gallery_page.html:5`, `blog/blog_page.html:6`
  - `templates/blocks/blockquote.html:3-4`, `heading_block.html:6-13`, `image_block.html:4-5`, `embed_block.html:3`, `paragraph_block.html:1`
  - `{{ page.body }}`: `standard_page.html:10`, `blog_page.html:33`, `bread_page.html:22`, `home_page.html:70`, `form_page.html:14`
  - `richtext`: `base/include/footer_text.html:4`, `base/form_page.html:11`, `form_page_landing.html:10`
  - Wagtail 7.0 · 8.0 노트
- **완료 상태**: 각 종류 페이지의 `<title>`, `<body class>`, 히어로 이미지, 본문 블록 출력, 푸터 문구, 문의 감사 문구가 올리기 전과 같다.
- **직접 해 볼 확인 방법**: P-05와 같은 HTML 저장 비교에서 `<title>`, `<body class="template-...">`, 히어로 `<img>`, 본문 블록 영역을 눈으로 비교한다.
- **얽힘**: 렌더링 묶음(P-05).
- **확인 수준**: 추측.

### P-15 8.1 동작 변경: sitemap과 리디렉션
- [ ] 올림
- **구분 / 판정**: 코드 / 위험
- **체크리스트**: 1(`/sitemap.xml`, 리디렉션)
- **내용**
  - 8.1 노트: `WAGTAIL_I18N_ENABLED`가 켜져 있으면 sitemap이 모든 로케일의 페이지 트리를 포함한다. 이 앱은 켜져 있어서 `/sitemap.xml`의 URL이 늘어난다.
  - 8.1 노트: 리디렉션 자동 생성이 라이브 페이지를 옮기거나 이름을 바꿀 때만 일어나고 초안에는 일어나지 않는다. 기존 리디렉션 데이터는 그대로다. 옛 동작을 원하면 `WAGTAILREDIRECTS_AUTO_CREATE = 'always'`다.
- **근거**: `urls.py:8,12`, `settings/base.py:87,189`. Wagtail 8.1 노트.
- **완료 상태**: `/sitemap.xml`이 응답하고 늘어난 URL이 의도한 것이라고 확인돼 있다. 기존 리디렉션이 지금처럼 동작한다. 자동 생성 정책이 결정돼 있다.
- **직접 해 볼 확인 방법**: 올리기 전에 `/sitemap.xml`을 저장해 두고 올린 뒤와 비교한다. 리디렉션 레코드 하나의 옛 주소가 새 주소로 가는지 확인한다.
- **얽힘**: 독립.
- **확인 수준**: 확인.

### P-16 문의 폼
- [ ] 올림
- **구분 / 판정**: 코드·템플릿 / 위험(낮음)
- **체크리스트**: 6
- **내용**
  - `AbstractEmailForm` 자체의 변화는 읽은 노트에 없다(8.0은 `submissions_list_view_class` 속성만 바꿨고 이 저장소는 쓰지 않는다).
  - Django 6.0은 `forms.URLField`의 기본 스킴을 `http`에서 `https`로 바꿨다. 문의 폼에 URL 필드가 있으면 입력값이 달라진다.
  - 메일은 개발과 운영 모두 콘솔 백엔드라 실제로 발송되지 않는다. 지금도 같고, 올려도 같아야 한다.
- **근거**: `base/models.py:342-363`, `settings/dev.py:5`, `settings/production.py:31`, `templates/base/form_page.html:27-60`, `form_page_landing.html`. Wagtail 8.0 · 8.1 노트, Django 6.0 노트.
- **완료 상태**: 문의를 보내면 감사 화면이 뜨고, 보낸 내용이 (콘솔에) 메일로 나오고, 필수 항목 표시와 오류 메시지와 CSRF가 지금처럼 동작한다.
- **직접 해 볼 확인 방법**: 문의 페이지에서 정상 제출, 필수 항목 비우고 제출, (있다면) URL 필드에 `example.com` 입력 제출을 한다. 개발 서버 콘솔에 메일이 출력되는지 본다.
- **얽힘**: 독립.
- **확인 수준**: 노트 항목은 확인, 이 앱에서의 영향은 추측.

### P-17 블로그 태그 경로와 목록 순서
- [ ] 올림
- **구분 / 판정**: 코드·데이터 / 위험
- **체크리스트**: 2(목록 순서, 태그 필터)
- **내용**
  - 태그 목록은 `RoutablePageMixin`의 `@route(r'^tags/([\w-]+)/$')`에 의존한다. 7.3 노트에 이 경로에서 문장부호를 지원하지 않는다는 문서 추가가 있고, 시그니처 변경은 노트에 없다.
  - `get_tags`는 태그 URL을 `self.get_parent().url`을 이어 붙여 직접 조립한다.
  - `django-taggit`이 2.1.0에서 `>=5.0,<7`로 크게 오른다. 태그 데이터가 그대로 이어지는지는 읽은 자료에 없다.
  - 글 목록은 `date_published` 내림차순이고 `live` 글만이어야 한다.
- **근거**: `blog/models.py:12,110-124,133,170,181-182,200`. `keep.md` 2절. PyPI wagtail/8.1 JSON(taggit 범위).
- **완료 상태**: 목록 순서가 올리기 전과 같고, 태그를 누르면 그 태그의 글만 남고 「Viewing all blog posts by …」 문구가 나온다. 없는 태그 주소는 안내 메시지와 함께 목록으로 돌아간다. 글 상세의 태그 단추도 같은 주소로 간다. 태그 수와 글-태그 연결 수가 올리기 전과 같다.
- **직접 해 볼 확인 방법**: 올리기 전에 블로그 목록의 글 제목 순서와 태그 하나의 필터 결과를 저장해 두고 올린 뒤 비교한다. 존재하지 않는 태그 주소(`.../tags/없는태그/`)도 한 번 연다.
- **얽힘**: 데이터 묶음(P-18).
- **확인 수준**: 추측.

### P-18 2.16 → 8.1 이전 경로와 DB 점검
- [ ] 올림
- **구분 / 판정**: 데이터 / 위험
- **체크리스트**: 9
- **내용**
  - 5.0에서 `wagtail.core`와 `edit_handlers`가 제거되고, 6.0에서 `modeladmin`, `Query` 이동, Elasticsearch 5·6 제거가 있고, 7.2에서 검색이 바뀌고, 7.3에서 `wagtailcore`에 `0097` 마이그레이션이 들어온다. 중간 판을 거쳐야 하는지, 어떤 순서가 맞는지는 「Upgrading」 문서 본문을 읽지 않아서 확인하지 못했다.
  - 7.3의 `wagtailcore_pagelogentry` 복합 인덱스 마이그레이션: 이미 인덱스가 있으면 `migrate --fake wagtailcore 0097`을 쓴다.
  - 로케일(`WAGTAIL_I18N_ENABLED`, en·de·ar)의 페이지 트리가 DB에 실제로 있는지 확인하지 못했다.
  - 이미지·문서 레코드(ID, 대체 텍스트, 초점 영역)는 노트에 바뀌었다는 언급이 없다. 7.3(JPEG·AVIF 품질)과 8.0(AVIF·WebP 변환)은 새로 만드는 렌디션에만 영향이 있다.
- **근거**: `settings/base.py:116-120,189-195`, `settings/production.py:37`. Wagtail 5.0 · 6.0 · 7.2 · 7.3 · 8.0 노트. `gap.md` 데이터 줄들.
- **완료 상태**: DB 사본에서 단계별로 올린 결과 페이지 수, 이미지 수, 태그 수, 사이트와 로케일, 리디렉션 수가 올리기 전과 같다. 그 경로가 문서로 남아 있어서 반복할 수 있다.
- **직접 해 볼 확인 방법**
  - **지금(올리기 전에)** 개수를 기록한다.
    `python manage.py shell -c "from wagtail.core.models import Page, Site, Locale; from wagtail.images.models import Image; from taggit.models import Tag; print(Page.objects.count(), Image.objects.count(), Tag.objects.count(), Site.objects.count(), Locale.objects.count())"`
  - 올린 뒤 같은 개수를 다시 센다. 올린 뒤에는 `wagtail.core.models` 대신 `wagtail.models`를 써야 한다.
  - 모든 시험은 DB 사본으로 한다.
- **얽힘**: 데이터 묶음(P-03, P-05, P-12, P-17).
- **확인 수준**: 추측.

---

## 올리지 않은 줄

`gap.md`의 줄 중 문제로 올리지 않은 것과 이유다. 다시 올리고 싶으면 이 줄에서 꺼내면 된다.

| gap.md의 줄 | 이유 (한 줄) |
|---|---|
| `settings/base.py:91` `DEFAULT_AUTO_FIELD` | 이 앱이 명시해 두어서 Django 6의 기본값 변경이 영향을 주지 않는다(확인). |
| `settings/base.py:152` `USE_L10N` | Django 5.0이 설정을 제거했지만 에러가 난다는 근거가 없고 기능에 영향이 없다(추측). P-01의 설정 정리 때 함께 지울 수 있다. |
| `settings/dev.py:8`, `production.py:34` `BASE_URL` | 5.0에서 인식이 안 되지만 영향은 관리자 알림 메일 링크이지 체크리스트의 기능이 아니다. 설정 정리 때 `WAGTAILADMIN_BASE_URL`로 옮기면 된다. |
| 이미지 렌디션 품질·포맷 변화 (7.3 JPEG·AVIF 품질, 8.0 AVIF·WebP) | 새로 만드는 렌디션의 화질이 달라질 뿐 기능이 깨지지 않는다. 7.3 노트 안에서 AVIF 품질 값(73과 61)이 어긋난다. |
| `locations/models.py` `is_open()` (영업 상태 문구) | Django 6 노트에 관련 변경이 없어 결과가 같을 가능성이 크다. 체크리스트 4절의 회귀 확인으로 충분하다(추측). |
| Django 5.0 폼 기본 렌더링 변경 | `form_page.html`이 필드를 하나씩 직접 렌더링해서 영향이 작다(P-16에 한 줄로 포함). |
| `templates/locations/location_page.html:109`, `settings/base.py:176` Google Maps 키와 `google.maps.Marker` | 업그레이드와 무관하고 구글 쪽 정책에 의존한다(추측). 공개된 데모 키라는 보안 사항은 별도로 다룰 일이다. |
| `urls.py:24` `/__debug__/`의 운영 노출 | 기존부터 있던 문제로 업그레이드가 만든 문제가 아니다. 판 변경 영향은 P-09에서 다룬다. |
| `templates/base.html:42-43` jQuery 1.12.4, Bootstrap, `header.html:8` ☰ 메뉴 | 저장소 안의 정적 파일이라 이번 업그레이드가 바꾸지 않는다(확인). 헤더 마크업 영향은 P-14에서 다룬다. |
| `RedirectMiddleware`의 기존 리디렉션 데이터 | 8.1이 바꾼 것은 자동 생성 규칙뿐이고 기존 데이터는 그대로다(P-15에 포함). |
| Wagtail 8.1.1 패치 노트 | 읽지 않았다. 문제가 아니라 조사 공백이라 `gap.md`의 「직접 확인하지 못한 것」에 이미 있다. |

## 이 초안의 한계
- 근거는 `gap.md`가 읽은 공식 문서와 PyPI 메타데이터, 그리고 저장소 코드다. 실제로 올려 본 것이 아니다. 「확인 수준」이 「추측」인 문제는 문서에 서술이 없거나 직접 돌려 보지 못한 것이다.
- Wagtail 「Upgrading」 본문의 단계별 절차는 읽지 않았다(P-05, P-18에 영향).
- Django 5.0 노트의 뒤쪽 일부는 요약으로만 읽었다.
