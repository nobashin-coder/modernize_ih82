# 업그레이드 갭 표 — Wagtail 2.16 → 8.1 · Django 4.0 → 6 · Python → 3.12

작성일 2026-12-10. 코드·설정은 고치지 않았고 아무것도 설치하지 않았다. 읽기만 했다.

## 읽은 것
- 내 요청과 체크리스트: `notes/request.md`, `notes/keep.md`
- 의존성과 코드: `requirements/`, `bakerydemo/`, `Dockerfile`, `runtime.txt`
- 설치된 판: `py -3.12 ..\setup\kituv.py pip list -p .venv`
- 공식 문서
  - Wagtail 「Upgrading Wagtail」 지원 표와 릴리스 노트 5.0 · 6.0 · 6.3 · 6.4 · 7.0 · 7.1 · 7.2 · 7.3 · 8.0 · 8.1
  - Django 릴리스 노트 5.0 · 5.1 · 5.2 · 6.0, 설치 FAQ의 Python 지원 표
  - PyPI 메타데이터: wagtail 8.1 `requires_dist`와 주요 패키지의 최신판

## 한 줄 결론
- **조합은 성립한다.** Wagtail 8.1은 Django 5.2 · 6.0 · 6.1과 Python 3.11~3.15를 지원한다. Django 6.0은 Python 3.12~3.14를 지원한다. 그래서 8.1 + Django 6.0 + Python 3.12는 지원 범위 안이다.
- **한 번에 올릴 수 없다.** 코드가 5.0과 6.0에서 제거된 경로를 쓰고 있고, 마이그레이션 파일도 같은 경로를 import한다.
- 아래 표의 「확인」 열에서 **확인**은 문서나 코드에서 직접 본 것이고, **추측**은 직접 확인하지 못한 것이다.

## 설치된 판 (.venv)

| 패키지 | 설치된 판 | Wagtail 8.1이 요구하는 범위 (PyPI `requires_dist`) |
|---|---|---|
| wagtail | 2.16.3 | — (8.1, `requires_python >=3.11`) |
| django | 4.0.10 | `Django>=5.2` |
| django-modelcluster | 5.3 | `>=6.5,<7.0` |
| django-taggit | 2.1.0 | `>=5.0,<7` |
| django-treebeard | 4.7.1 | `>=4.8,<6.0` |
| djangorestframework | 3.15.1 | `>=3.18.0,<4.0` |
| django-filter | 21.1 | `>=23.3` |
| draftjs-exporter | 2.1.7 | `>=7.3.0,<8.0` |
| beautifulsoup4 | 4.9.3 | `>=4.13.3,<5` |
| willow | 1.4.1 | `Willow[heif]>=1.11.0,<2` |
| pillow | 9.5.0 | `>=9.1.0` (충족) |
| telepath | 0.3.1 | `>=0.3.1,<1` (충족) |
| 없음 (새로 필요) | — | django-ninja `>=1.6.3,<2.0`, pydantic `>=2,<3`, laces `>=0.1,<0.2`, django-tasks `>=0.9,<0.13`, modelsearch `>=1.3.2,<1.4`, swapper `>=1.4,<2`, django-permissionedforms `>=0.1,<1.0` |

## 갭 표

체크리스트 번호는 `notes/keep.md`의 절 번호이다. 1 메뉴·공통, 2 블로그, 3 빵, 4 매장, 5 검색, 6 문의, 7 그 밖의 화면, 8 외부 연동 API, 9 데이터를 가리킨다.
구분 열의 「막음」은 이 줄을 고치지 않으면 설치나 기동이 안 되는 것이다. 「위험」은 올라가긴 하지만 기능이 깨지거나 달라질 수 있는 것이다.

| 분류 | 판정 | 현재 위치 (파일:줄) | 요구 / 변경 (패키지·범위) | 영향 체크리스트 | 근거 | 확인 |
|---|---|---|---|---|---|---|
| 패키지 | 막음 | `requirements/base.txt:3` `wagtail>=2.16,<2.17` | wagtail 8.1은 `Django>=5.2`, `requires_python >=3.11`을 요구한다. 위 핀과 양립할 수 없다. | 전부 | PyPI wagtail/8.1 JSON | 확인 |
| 패키지 | 막음 | `requirements/base.txt:1` `Django>=4.0,<4.1` (설치 4.0.10) | wagtail 8.1이 `Django>=5.2`를 요구한다. 8.1 표에 오른 Django는 5.2 · 6.0 · 6.1이다. | 전부 | PyPI wagtail/8.1 JSON, Wagtail 「Upgrading」 표 | 확인 |
| 패키지 | 막음 | `Dockerfile:1,33` `python:3.9-slim`, `python3.9 -m venv` / `runtime.txt:1` `python-3.10.2` | wagtail 8.1은 `>=3.11`을 요구하고, 8.1 노트는 "Python 3.10 is no longer supported"라고 적었다. Django 6.0은 3.12~3.14만 지원한다. | 전부 | PyPI wagtail/8.1 JSON, Wagtail 8.1 노트, Django 6.0 노트 | 확인 |
| 패키지 | 막음 | `requirements/production.txt:2` `elasticsearch==5.5.3` / `bakerydemo/settings/production.py:54` `wagtail.search.backends.elasticsearch5` | 6.0 노트에 "The Elasticsearch 5 and 6 backends have been removed"라고 적혀 있다. 7.2부터 검색은 외부 modelsearch 라이브러리가 맡고, Elasticsearch 9용 백엔드가 따로 있다(`elasticsearch` 최신 9.6.0). `production.py:51`의 `RequestsHttpConnection` import가 새 클라이언트에서 유지되는지는 확인하지 못했다. | 5 | Wagtail 6.0 · 7.2 노트, PyPI elasticsearch | 제거는 확인, `RequestsHttpConnection`은 추측 |
| 패키지 | 막음 | `bakerydemo/base/wagtail_hooks.py:1-2,71-72` `wagtail.contrib.modeladmin` / `settings/base.py:57` | 6.0에서 앱이 제거됐다. 대체는 외부 패키지 `wagtail-modeladmin`(최신 2.5.0, `Wagtail>=7.0` 요구, 유지보수 모드)이다. 지금 requirements에는 없다. | 9 (관리자 화면. 사용자 화면은 아님) | Wagtail 6.0 노트, PyPI wagtail-modeladmin | 확인 |
| 패키지 | 막음 | `requirements/base.txt:5` `django-debug-toolbar>=3.2,<4` (설치 3.8.1) | 최신 9.0.0은 `django>=5.2`를 요구한다. `<4` 핀은 Django 5.2·6에 대응하는 판을 막는다. 3.8.1이 Django 6에서 도는지는 확인하지 못했다. 이 앱은 `urls.py:5,24`와 `settings/base.py:66,78`에서 조건 없이 불러서, 깨지면 모든 화면이 죽는다. | 전부 | PyPI django-debug-toolbar | 핀과 요구 범위는 확인, 3.8.1의 Django 6 동작은 추측 |
| 패키지 | 막음 | `requirements/base.txt:4` `wagtailfontawesome>=1.1.3,<1.2` (설치 1.1.4) | PyPI 최신은 1.2.1이고 2020-01-20 이후 갱신이 없다. 메타데이터는 `Django>=1.7.1`, `wagtail>=1.4.0`뿐이고 Python 3.12 분류자가 없다. 핀 `<1.2`는 최신판을 막는다. 8.1과의 호환은 확인하지 못했다. 이 패키지는 관리자 메뉴 아이콘(`fa-*`)에만 쓰인다(`blocks.py:48,59,66`, `wagtail_hooks.py`). | 9 (관리자) | PyPI wagtailfontawesome | 핀·메타데이터는 확인, 호환은 추측 |
| 패키지 | 위험 | `requirements/base.txt:2` `django-dotenv==1.4.1` (`manage.py:5,9`, `wsgi.py:12,16`) | Python 분류자가 3.4에서 끝나고 `requires_python`이 없다. 3.12에서 되는지는 확인하지 못했다. 안 되면 기동이 안 된다. | 전부 | PyPI django-dotenv | 메타데이터는 확인, 동작은 추측 |
| 패키지 | 위험 | `requirements/production.txt:4` `dj-database-url==0.4.1` | 최신은 3.1.2다. 0.4.1이 Django 6에서 도는지는 확인하지 못했다. | 전부 (운영 DB) | PyPI dj-database-url | 추측 |
| 패키지 | 위험 | `requirements/production.txt:5` `uwsgi>=2.0.17,<2.1` / `Procfile:2` | 최신 2.0.31이 핀 안이다. 메타데이터에 분류자가 없어 3.12 빌드 가능 여부를 알 수 없다. | 전부 (운영 기동) | PyPI uwsgi | 추측 |
| 패키지 | 위험 | `requirements/production.txt:6` `psycopg2>=2.7,<3.0` | 최신 2.9.13은 3.12 분류자가 있다. Django 6의 psycopg2 지원은 Django 릴리스 노트에 언급이 없다. | 전부 (운영 DB) | PyPI psycopg2, Django 6.0 노트 | 추측 |
| 패키지 | 위험 | `requirements/production.txt:7` `whitenoise>=5.0,<5.1` / `settings/production.py:91-92` | 최신 6.12.0이다. 5.0이 Django 6에서 도는지는 확인하지 못했다. | 전부 (운영 정적 파일) | PyPI whitenoise | 추측 |
| 패키지 | 위험 | `requirements/production.txt:8,9,12,13` `boto3==1.9.189`, `google-cloud-storage==1.20.0`, `botocore<1.13`, `aws-requests-auth==0.4.0` | 2019년대 판이다. Python 3.12에서 도는지는 확인하지 못했다. | 7 · 9 (운영 이미지 저장) | 코드 · requirements | 추측 |
| 패키지 | 위험 | `requirements/production.txt:10` `django-storages>=1.8,<1.9` / `settings/production.py:101,110` | 최신 1.14.6의 Django 분류자는 5.1까지다(5.2·6.0 분류자 없음). 구판 1.8의 Django 6 동작은 확인하지 못했다. | 7 · 9 | PyPI django-storages | 추측 |
| 패키지 | 위험 | `requirements/production.txt:14,15` `django-redis==5.2.0`, `django_cache_url==2.0.0` | 최신 django-redis 7.0.0은 `Django>=5.2,<7.0`, 최신 django-cache-url 3.4.6은 Django 6.0 분류자가 있다. 현재 핀이 Django 6에서 도는지는 확인하지 못했다. | 전부 (캐시) | PyPI | 추측 |
| 코드 | 막음 | `bakerydemo/base/blocks.py:3`, `base/models.py:16,17`, `blog/models.py:14,15`, `breads/models.py:10,11`, `locations/models.py:9,11`, `search/views.py:5`, `base/templatetags/navigation_tags.py:3`, `base/management/commands/load_initial_data.py:8`, `urls.py:9` | 모듈 `wagtail.core`가 5.0에서 제거됐다. 3.0 노트에 "other modules under `wagtail.core` can now be found under `wagtail`"라고 적혀 있다. urls는 `wagtail.core.urls` → `wagtail.urls` 계열로 옮겨야 한다. | 전부 | Wagtail 3.0 · 5.0 노트 | 확인 |
| 코드 | 막음 | `bakerydemo/settings/base.py:60` `'wagtail.core'` (INSTALLED_APPS) | `wagtail.core` 모듈이 5.0에서 사라졌다. INSTALLED_APPS 항목의 새 이름은 내가 읽은 노트에 적혀 있지 않다. 다만 7.3 노트가 DB 앱 이름을 `wagtailcore`(마이그레이션 `0097`)로 쓰므로 앱 레이블은 유지되는 것으로 보인다. | 전부 | Wagtail 5.0 · 7.3 노트 | 제거는 확인, 새 이름은 추측 |
| 코드 | 막음 | `base/models.py:8` `wagtail.admin.edit_handlers`, `blog/models.py:13`, `breads/models.py:7`, `locations/models.py:10` | `wagtail.admin.edit_handlers`가 5.0에서 제거됐다(3.0에서 `wagtail.admin.panels`로 이름 변경). | 9 (관리자 편집 화면) | Wagtail 3.0 · 5.0 노트 | 확인 |
| 코드 | 막음 | `ImageChooserPanel`: `base/models.py:19,60,130,253,261,321,356`, `blog/models.py:16,82,156`, `breads/models.py:14,127,174`, `locations/models.py:13,123,169` / `StreamFieldPanel`: `base/models.py:14,129,265,320,357`, `blog/models.py:13,83`, `breads/models.py:8,128`, `locations/models.py:10,170` / `SnippetChooserPanel`: `blog/models.py:18,38` | 5.0에서 "ImageChooserPanel, DocumentChooserPanel and SnippetChooserPanel are removed", StreamFieldPanel도 제거 목록에 있다. 3.0 노트는 `FieldPanel`로 바꾸라고 한다. `wagtail.images.edit_handlers`, `wagtail.snippets.edit_handlers` 모듈 자체는 읽은 노트에 이름이 나오지 않는다. | 9 (관리자 편집) | Wagtail 3.0 · 5.0 노트 | 패널은 확인, 두 모듈 경로는 추측 |
| 코드 | 위험 | `base/models.py:13,257,269,273,277` `PageChooserPanel` | 3.0 노트는 `page_type`이나 `can_choose_root`를 쓸 때만 필요하다고 했다. 5.0 제거 목록에는 없다. 8.1에서의 가능 여부는 읽은 노트에 없다. | 7 (홈 추천 영역 편집) | Wagtail 3.0 · 5.0 노트 | 추측 |
| 코드 | 위험 | `FieldPanel(..., classname="full" / "col6")`: `base/models.py:55,56,128,359,362,363`, `blog/models.py`, `breads/models.py`, `locations/models.py` / `blocks.py:26` `CharBlock(classname="title")` | `classname` 인자의 변화는 읽은 노트에 없다. 7.0은 `MenuItem`과 이미지 포맷의 `classnames` → `classname` 변경만 다룬다. | 9 (관리자) | Wagtail 7.0 노트 | 추측 |
| 코드 | 막음 | `bakerydemo/search/views.py:6` `from wagtail.search.models import Query` / `search/views.py:38` `Query.get(...)`, 이어서 `add_hit()` / `settings/base.py:44` | `Query` 모델이 5.0에서 `wagtail.contrib.search_promotions`로 이동했고, 6.0에서는 `wagtail.search`의 일부가 아니다. 이 import가 깨지면 검색 화면이 500이 된다. `Query.get`과 `add_hit`이 새 위치에 남아 있는지는 노트에 없다. | 5 (검색 전체, 검색 기록) | Wagtail 5.0 · 6.0 노트 | import 이동은 확인, 메서드 유지는 추측 |
| 코드 | 막음 | `settings/base.py:181-182` `'BACKEND': 'wagtail.search.backends.database'`, `'INDEX': 'bakerydemo'` | 8.0에서 `INDEX`가 `INDEX_PREFIX`로 바뀌었다(`"INDEX": "mysite"` → `"INDEX_PREFIX": "mysite_"`). DB 백엔드는 `INDEX`를 쓰지 않는다고 7.2 노트가 말한다. DB 백엔드 검색 결과 자체가 같은지는 노트에 없다. | 5 | Wagtail 7.2 · 8.0 노트 | 설정 변경은 확인, 결과 동일성은 추측 |
| 코드 | 위험 | `search/views.py:13-50` `BlogPage.objects.live().search(...)` 3종과 `Page.objects.live().search(...)`, `base/models.py:20,27,63` `index.Indexed`, `index.SearchField` | 7.2부터 검색이 외부 modelsearch 라이브러리로 옮겨졌다. `wagtail.search.index`의 import 경로가 유지되는지는 읽은 노트에 없다. 5.0은 Elasticsearch의 부분 일치를 없애 검색어 앞부분만 쓴 질의의 결과가 달라질 수 있다고 한다. | 5 | Wagtail 5.0 · 7.2 노트 | 추측 |
| 코드 | 위험 | `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142` `StreamField(...)` (`use_json_field` 없음) | 5.0은 "StreamField definitions must include `use_json_field=True`"를 요구했고, 6.0부터는 인자가 필요 없고 효과도 없다. 올라가는 중간 단계에서 이 인자를 한 번 넣어 DB 변환 마이그레이션을 만들어야 한다. 어느 단계에서 어떻게 만드는지는 읽은 노트에 없다. | 2 · 3 · 4 · 7 (본문) · 9 | Wagtail 3.0 · 5.0 · 6.0 노트 | 인자 규칙은 확인, 변환 절차는 추측 |
| 코드 | 막음 | 마이그레이션 `base/0001:8-9`, `base/0002:6-7`, `blog/0001:10-11`, `blog/0003:6-7`, `breads/0001:8-9`, `breads/0003:6-7`, `locations/0001:9-10`, `locations/0003:6-7`의 `import wagtail.core.blocks`, `import wagtail.core.fields` | `wagtail.core`가 5.0에서 제거돼서 이 파일들은 import에서 실패한다. 5.0 노트는 `use_json_field` 규칙에서 "except migrations created before Wagtail 5.0"이라고 예외를 두지만, 오래된 마이그레이션이 `wagtail.core` import를 계속 받아 주는지는 노트에 없다. | 9 (DB를 새 환경에 만들 때), 전부 | Wagtail 5.0 노트 | 제거는 확인, 마이그레이션 동작은 추측 |
| 코드 | 위험 | `blog/migrations/0001:9` `wagtail.contrib.routable_page.models`, `0001:39` `bases=(RoutablePageMixin, 'wagtailcore.page', ...)` / 의존성 `('wagtailcore', '0032_add_bulk_delete_page_permission')` (`base/0001:20` 등) | 마이그레이션이 `wagtailcore`의 0032번에 의존한다. 8.1의 `wagtailcore` 마이그레이션 목록에 0032가 남아 있는지는 노트에 없다. | 9 | 코드 | 추측 |
| 코드 | 위험 | `settings/dev.py:8`, `settings/production.py:34` `BASE_URL` | 5.0 노트에 "The `BASE_URL` setting is no longer recognized"라고 적혀 있다. 3.0 노트에서 `WAGTAILADMIN_BASE_URL`로 바뀌었다. 알림 메일의 링크가 틀어진다. | 6 (문의 메일 링크가 아니라 관리자 알림) | Wagtail 3.0 · 5.0 노트 | 확인 |
| 코드 | 위험 | `base/models.py:342-363` `FormPage(AbstractEmailForm)`, `FormField(AbstractFormField)` / `settings/dev.py:5`, `settings/production.py:31` `EMAIL_BACKEND = console` | 8.0 노트에 "Setting `submissions_list_view_class` on form page models no longer works"가 있다(이 저장소는 안 씀). 8.1에는 "Use credentials configured in the `MAILERS` setting on Django 6.1"이 있다. Django 6.0은 `send_mail` 등의 선택 인자를 위치 인자로 넘기는 것을 deprecate했다. 이 앱은 메일을 콘솔로만 내보낸다(원래 동작). `AbstractEmailForm` 자체의 변경은 읽은 노트에 없다. | 6 | Wagtail 8.0 · 8.1 노트, Django 6.0 노트 | 노트 항목은 확인, 이 앱에서의 영향은 추측(낮음) |
| 코드 | 위험 | `bakerydemo/api.py:1-3,9,15-17` `wagtail.api.v2.views.PagesAPIViewSet`, `wagtail.api.v2.router.WagtailAPIRouter`, `wagtail.images.api.v2.views`, `wagtail.documents.api.v2.views` / `settings/base.py:55` | 8.1 노트: "From Wagtail 8.2, using the built-in v2 API will raise deprecation warnings, to be removed in version 9.0". 8.0은 v3 API 미리보기를 추가했지만 v2 출력은 바꾸지 않았다고 한다. `/api/v2/pages/` 응답의 키와 값이 그대로인지(`meta`, `locale`, `alias_of` 등)는 읽은 노트에 적혀 있지 않다. **8.1에서도 v2 자체는 동작한다.** | 8 | Wagtail 8.0 · 8.1 노트 | 사용 가능은 확인, 응답 동일성은 추측 |
| 코드 | 위험 | `blog/models.py:12,133,181-182` `RoutablePageMixin`, `@route(r'^tags/([\w-]+)/$')`, `blog/models.py:200` `serve_preview(self, request, mode_name)` | 7.3 노트에 `RoutablePageMixin` 경로에서 문장부호를 지원하지 않는다는 문서 추가가 있다. 시그니처 변경은 읽은 노트에 없다. | 2 (태그 필터) | Wagtail 7.3 노트 | 추측(낮음) |
| 코드 | 위험 | `blog/models.py:110-124` `get_tags`가 `ClusterTaggableManager` 태그의 URL을 직접 문자열로 조립 | 코드가 `self.get_parent().url`을 이어 붙인다. 8.1의 "여러 표현을 같은 URL에서 Accept 헤더로 고르는" 기능이나 로케일 변화가 이 URL 형태를 바꾸는지는 노트에 없다. taggit은 설치 2.1.0 → 요구 `>=5.0,<7`로 크게 오른다. | 2 | 코드, PyPI wagtail/8.1 JSON | 추측 |
| 코드 | 위험 | `locations/models.py` `is_open()` (`datetime.now()`, 시간대 없음) / `settings/base.py:152,154` `USE_L10N = True`, `USE_TZ = True` | Django 5.0이 `USE_L10N`을 제거했다. 설정에 남겨 두어도 에러가 나는지는 노트에 없다(추측: 무시됨). `datetime.now()` 문제는 Django 6에서 언급이 없어서, 영업 상태 문구는 지금과 같게 나올 가능성이 크다. | 4 | Django 5.0 노트 | 제거는 확인, 영향은 추측 |
| 코드 | 위험 | `settings/base.py:91` `DEFAULT_AUTO_FIELD = "django.db.models.AutoField"` | Django 6.0은 기본을 `BigAutoField`로 바꿨다. 이 앱은 명시해 두었으므로 영향이 없다. | 9 | Django 6.0 노트 | 확인 |
| 코드 | 위험 | `settings/production.py:92` `STATICFILES_STORAGE`, `:101,110` `DEFAULT_FILE_STORAGE` | Django 5.1이 `DEFAULT_FILE_STORAGE`, `STATICFILES_STORAGE` 설정을 제거했다(`STORAGES`로 대체). 운영 설정에서 정적 파일과 업로드 저장소 지정이 무시돼서 정적 파일과 이미지 경로가 바뀐다. | 1 · 7 · 9 (운영) | Django 5.1 노트 | 확인 |
| 코드 | 위험 | `bakerydemo/urls.py:8` `wagtail.contrib.sitemaps.views.sitemap`, `:12` `path('sitemap.xml', sitemap)` / `settings/base.py:189` `WAGTAIL_I18N_ENABLED = True` | 8.1 노트: i18n이 켜져 있으면 sitemap이 모든 로케일의 페이지 트리를 포함한다. `/sitemap.xml` 출력이 늘어난다. Django 5.0은 `ping_google()`을 제거했다(이 앱은 안 씀). | 1 | Wagtail 8.1 노트, Django 5.0 노트 | 확인 |
| 코드 | 위험 | `settings/base.py:87` `wagtail.contrib.redirects.middleware.RedirectMiddleware` | 8.1 노트: 이제 라이브 페이지를 옮기거나 이름을 바꿀 때만 리디렉션을 자동으로 만들고 초안은 만들지 않는다(`WAGTAILREDIRECTS_AUTO_CREATE = 'always'`로 복원). 기존 리디렉션 데이터는 그대로다. | 1 | Wagtail 8.1 노트 | 확인 |
| 템플릿 | 위험 | `templates/base.html:7` `self.get_verbose_name`, `includes/head.html:16-23` `self.seo_title`·`self.title`·`self.search_description`, `base/gallery_page.html:5` `self.image`, `blog/blog_page.html:6` `self.image` | Wagtail 페이지 템플릿의 `self` 변수가 8.1에서 유지되는지는 읽은 노트에 적혀 있지 않다. 안 되면 모든 화면의 제목·본문 class·히어로 이미지가 깨진다. | 전부 | 템플릿 | 추측 |
| 템플릿 | 위험 | `templates/blocks/blockquote.html:3-4`, `heading_block.html:6-13`, `image_block.html:4-5`, `embed_block.html:3`, `paragraph_block.html:1` (`self.*`, `{{ self }}`), `{{ page.body }}`(`standard_page.html:10`, `blog_page.html:33`, `bread_page.html:22`, `home_page.html:70`, `form_page.html:14`) | StreamField 블록 템플릿의 `self`가 유지되는지는 노트에 없다(7.0은 `get_template`이 `value`를 첫 인자로 받는다고만 한다). 8.0은 블록 `id`를 템플릿 컨텍스트로 노출한다(추가일 뿐). | 2 · 3 · 4 · 7 | Wagtail 7.0 · 8.0 노트 | 추측 |
| 템플릿 | 위험 | `templates/base/include/footer_text.html:4` `footer_text\|richtext`, `base/form_page.html:11` `page.intro\|richtext`, `form_page_landing.html:10` `thank_you_text\|richtext` | `richtext` 필터의 변화는 읽은 노트에 없다. 7.0에 `expand_db_html`을 문서화했다는 항목만 있다. | 1 · 6 | Wagtail 7.0 노트 | 추측(낮음) |
| 템플릿 | 위험 | `templates/base/form_page.html:27-60` 폼을 `{{ field }}`로 수동 렌더링 | Django 5.0이 폼 기본 렌더링을 div 기반으로 바꿨지만(요약 기준), 이 템플릿은 필드를 하나씩 직접 렌더링하므로 영향이 작다. 6.0은 `forms.URLField`의 기본 스킴을 `http` → `https`로 바꿨다. 문의 폼에 URL 필드가 있으면 입력값이 달라진다. | 6 | Django 5.0 · 6.0 노트 | 확인(영향은 낮음) |
| 템플릿 | 위험 | `templates/base/gallery_page.html:5`, `tags/gallery.html:3-4` `{% image ... fill-285x200-c100 %}`, `blog_index_page.html`, `breads_index_page.html`, `locations_index_page.html:19` `{% image ... fill-660x270-c75 %}` | `fill-` 필터 자체의 변화는 읽은 노트에 없다. 다만 7.3이 JPEG 기본 품질을 85 → 76으로 낮췄고(새로 만드는 렌디션에만 적용), 8.0이 AVIF·WebP를 PNG로 바꾸지 않는다. 기존 이미지가 눈에 띄게 달라질 수 있다. | 2 · 3 · 4 · 7 | Wagtail 7.3 · 8.0 노트 | 확인 |
| 템플릿 | 위험 | `templates/locations/location_page.html:109`, `settings/base.py:176` Google Maps 스크립트와 `google_map_api_key` | 업그레이드와는 무관하지만 지도 호출에 공개된 데모 키를 쓰고 있다. `google.maps.Marker` 호출(`:99`)은 구글 쪽 정책 변화에 의존한다. 이 점은 문서에서 확인한 것이 아니라 알려진 바에 의존한 추측이다. | 4 | 코드 | 추측 |
| 프런트 | 위험 | `templates/base.html:42-43` jQuery 1.12.4, Bootstrap(js), `includes/header.html:8` `data-toggle="collapse"` | 이 파일들은 저장소 안의 정적 파일(`bakerydemo/static/js`)이고 pip 패키지가 아니다. Wagtail·Django 업그레이드가 직접 바꾸지 않는다. 다만 `templates/` 쪽 마크업이 바뀌지 않아야 ☰ 단추가 그대로 동작한다. 위 템플릿 `self` 문제가 생기면 헤더도 영향을 받는다. | 1 | 코드 | 직접 영향은 없음(확인), 간접 영향은 추측 |
| 프런트 | 위험 | `settings/base.py` `STATICFILES_DIRS`, `STATIC_ROOT`, `production.py:91` WhiteNoise | Django 5.1이 `STATICFILES_STORAGE` 설정을 제거해서, 운영에서 압축·해시 파일명이 적용되지 않을 수 있다(해시 파일명이 빠지면 캐시 무효화가 안 된다). | 1 · 7 | Django 5.1 노트 | 확인(영향 범위는 추측) |
| 프런트 | 위험 | `urls.py:24` `/__debug__/` | 운영에서도 열린다. 새 debug-toolbar 판으로 바꾸면 `INTERNAL_IPS` 설정이 필요해질 수 있다(코드에 주석 처리된 항목이 있다, `settings/base.py` 25-33행 부근). | 전부 | 코드 | 추측 |
| 데이터 | 막음 | `bakerydemo/base/fixtures/bakerydemo.json`, `load_initial_data.py` `call_command('loaddata', ...)`, `docker-entrypoint.sh:16` | 7.3 노트: "Fixtures must now specify an explicit `locale_id` value". 이 픽스처에는 `locale` 항목이 하나도 없다(`"locale"` 0건). 새 판에서 `load_initial_data`가 실패할 가능성이 높다. | 9 (초기 데이터), 전부 | Wagtail 7.3 노트, 픽스처 grep | 노트와 픽스처는 확인, 실제 실패는 추측 |
| 데이터 | 위험 | `bakerydemodb` (SQLite, `settings/base.py:116-120`), `settings/production.py:37` | 2.16 → 8.1은 한 번에 점프하는 게 아니라 중간 판을 거쳐야 한다. 5.0에서 `wagtail.core`와 `edit_handlers`가 제거되고, 6.0에서 `modeladmin`과 `Query` 이동과 ES5 제거가 이어지고, 7.2에서 검색이 바뀐다. 중간 판 경로는 「Upgrading」 문서를 따로 읽어야 하고 이번에는 읽지 않았다. | 9 | Wagtail 5.0 · 6.0 · 7.2 노트 | 추측 |
| 데이터 | 위험 | 페이지 본문 `StreamField` 컬럼 (`base_*`, `blog_*`, `breads_*`, `locations_*`의 `body`) | 2.16의 StreamField는 텍스트로 저장돼 있다. 5.0이 `use_json_field=True`를 요구한 것은 JSON 저장 전환을 뜻하지만, 변환 절차와 기존 본문이 같은 모양으로 렌더링되는지는 읽은 노트에 없다. | 2 · 3 · 4 · 7 · 9 | Wagtail 3.0 · 5.0 · 6.0 노트 | 추측 |
| 데이터 | 위험 | 검색 기록 `wagtailsearch.Query`의 누적 조회수 (`search/views.py:38`) | 5.0 노트: `Query`가 `search_promotions`로 이동했고, 데이터를 옮기려면 `copy_daily_hits_from_wagtailsearch` 명령을 써야 한다. 하지 않으면 과거 검색 기록이 새 모델에 없다. | 5 | Wagtail 5.0 노트 | 확인 |
| 데이터 | 위험 | 검색 색인 | 7.2 노트가 업그레이드 후 `update_index`를 권한다(ES 기준 서술). DB 백엔드의 색인 재생성 필요 여부는 노트에 없다. 색인을 다시 만들지 않으면 검색 결과가 비어 보일 수 있다. | 5 | Wagtail 7.2 노트 | 추측 |
| 데이터 | 위험 | `taggit` 태그 테이블, `blog_blogpagetag` | taggit 2.1.0 → 5.x/6.x로 크게 올라간다. 태그 데이터의 마이그레이션 문제는 읽은 자료에 없다. | 2 | PyPI wagtail/8.1 JSON | 추측 |
| 데이터 | 위험 | 이미지·문서 파일 (`bakerydemo/media/`, `base/fixtures/media/original_images/`) | 7.3이 새로 만드는 렌디션의 JPEG 품질과 AVIF 품질을 바꿨고, 8.0이 AVIF·WebP 변환 정책을 바꿨다. 이미지 레코드(ID, 대체 텍스트, 초점 영역)는 노트에서 바뀌었다는 언급이 없다. | 7 · 8 · 9 | Wagtail 7.3 · 8.0 노트 | 확인(레코드 유지는 추측) |
| 데이터 | 위험 | `settings/base.py:189-195` `WAGTAIL_I18N_ENABLED = True`, 로케일 en · de · ar | 7.3은 로케일을 픽스처에서 해석하지 않도록 했고(위 픽스처 줄), 8.1은 sitemap이 모든 로케일을 포함하도록 했다. 3개 로케일 페이지 트리가 실제로 DB에 있는지는 확인하지 못했다. | 1 · 9 | Wagtail 7.3 · 8.1 노트 | 추측 |
| 데이터 | 위험 | 마이그레이션 `wagtailcore` 7.3의 `0097` | 7.3은 `wagtailcore_pagelogentry`에 복합 인덱스를 추가하는 마이그레이션을 넣었다. 이미 인덱스가 있으면 `migrate --fake wagtailcore 0097`을 써야 한다. 이 DB에 로그 데이터가 얼마나 있는지는 확인하지 못했다. | 9 | Wagtail 7.3 노트 | 확인 |

## 체크리스트(keep.md)별 위험 요약

| 절 | 위험 있음 | 이유 (위 표의 분류) |
|---|---|---|
| 1 메뉴·공통 | 있음 | `self` 변수(템플릿), sitemap의 로케일 확장(코드), 리디렉션 자동 생성 변경(코드), 정적 파일 저장소 설정 제거(코드), debug-toolbar 판(패키지). ☰ 메뉴의 jQuery·Bootstrap은 영향이 없다(프런트). |
| 2 블로그 | 있음 | 본문 StreamField(코드·데이터), `RoutablePageMixin` 태그 경로(코드), taggit 대폭 상향(패키지·데이터), 이미지 품질 변화(템플릿). |
| 3 빵 | 있음 | 본문 StreamField, `ParentalManyToManyField`는 노트에 변화가 없음. 원산지·종류는 `ForeignKey`라 위험이 낮다. |
| 4 매장 | 낮음 | `is_open`은 Django 6에서 언급이 없어 같게 나올 가능성이 크다. 지도는 구글 쪽 의존이다. |
| 5 검색 | **높음** | `Query` import 이동(막음), `INDEX` 변경(막음), 검색 모듈 교체(7.2), 색인 재생성, ES5 제거(운영), 과거 검색 기록 이전. |
| 6 문의 | 중간 | `AbstractEmailForm`(노트상 변화 없음), `forms.URLField`의 https 기본, 메일은 콘솔 백엔드라 실제 발송은 지금도 되지 않는다. |
| 7 그 밖의 화면 | 있음 | 갤러리·홈의 `{% image %}`, 블록 템플릿의 `self`, 홈의 `PageChooserPanel`. |
| 8 외부 연동 API | **중간~높음** | v2는 8.1에서도 동작하지만 8.2부터 경고, 9.0에서 제거 예정이다. 응답 키와 값의 동일성은 직접 확인하지 못했다. **업그레이드 전 `/api/v2/pages/` 응답을 저장해 두고 비교해야 한다.** |
| 9 데이터 | **높음** | StreamField 저장 방식, 픽스처의 `locale_id`, 마이그레이션의 `wagtail.core` import, 검색 기록 이전, 중간 판 경로. |

## 직접 확인하지 못한 것 (모두 「추측」으로 표시)
- 설치된 판이 아니라 PyPI 메타데이터로만 본 패키지들의 Python 3.12·Django 6 동작.
- 템플릿 `self`와 블록 템플릿 `self`가 8.1에서 유지되는지(노트에 서술 없음).
- `/api/v2/pages/` 응답 키의 변화(노트에 서술 없음).
- 중간 판을 거치는 올바른 경로와 StreamField 데이터 변환 절차(「Upgrading」 본문은 읽지 않음).
- `wagtail.search.index`, `Query.get`, `add_hit`이 새 위치에 남아 있는지.
- 노트 두 페이지의 내용이 서로 어긋난다. 7.3의 AVIF 기본 품질이 한 곳에서는 73, 다른 곳에서는 61로 적혀 있고, 7.2는 Python 3.8과 3.9 중 무엇이 빠졌는지 불일치한다. 영향이 작아 확정하지 않았다.
- Django 5.0 노트의 뒤쪽 약 10,000자는 요약으로만 읽었다(폼 렌더링 항목이 여기에 해당).
- Wagtail 8.1.1 패치 노트는 읽지 않았다.

## 출처
- https://docs.wagtail.org/en/stable/releases/upgrading.html
- https://docs.wagtail.org/en/stable/releases/ 의 5.0 · 6.0 · 6.3 · 6.4 · 7.0 · 7.1 · 7.2 · 7.3 · 8.0 · 8.1 페이지
- https://docs.djangoproject.com/en/dev/releases/6.0/ 및 stable의 5.0 · 5.1 · 5.2, https://docs.djangoproject.com/en/stable/faq/install/
- https://pypi.org/pypi/wagtail/8.1/json 및 위 패키지들의 PyPI JSON
