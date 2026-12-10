"""기능 중심 테스트의 공통 부품.

지키는 것은 「옳은 동작」이 아니라 「지금 동작」(2022 원본이 실제로 낸 출력)이다.
기대값은 tests/expected/<ID>.json 에 있고, 일반 실행에서는 읽기만 한다.
FEATURE_CAPTURE=1 로 돌리면 아직 없는 기대값 파일만 쓴다(있으면 덮어쓰지 않는다).
"""
import json
import os
import re
import shutil
import tempfile
from datetime import datetime as real_datetime
from pathlib import Path
from unittest import mock

from bs4 import BeautifulSoup
from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management import call_command
from django.test import TestCase, override_settings

EXPECTED_DIR = Path(__file__).resolve().parent / 'expected'
FIXTURES_DIR = Path(settings.PROJECT_DIR) / 'base' / 'fixtures'
CAPTURE = os.environ.get('FEATURE_CAPTURE') == '1'

_MEDIA = tempfile.mkdtemp(prefix='bakery-test-media-')


def tearDownModule():  # pragma: no cover
    shutil.rmtree(_MEDIA, ignore_errors=True)


# ---- 화면 읽기: 유저가 보는 글 · 순서 · 링크만 ---------------------------------

def _body(html):
    soup = BeautifulSoup(html, 'html.parser')
    for t in soup(['script', 'style', 'noscript', 'head', 'svg']):
        t.decompose()
    return soup


def lines(html):
    """화면에 보이는 글을 줄 단위로(공백 정리, 빈 줄 제거)."""
    soup = _body(html)
    out = []
    for raw in soup.get_text('\n').split('\n'):
        s = ' '.join(raw.split())
        if s:
            out.append(s)
    return out


def links(html, within=None):
    soup = _body(html)
    root = soup
    if within:
        root = soup.select_one(within)
        if root is None:
            return None
    return [[' '.join(a.get_text(' ').split()), a['href']] for a in root.find_all('a', href=True)]


def strip_hash(s):
    # 이미지 변환 파일 이름의 해시(있다면)는 버전마다 다를 수 있다.
    # 저장소가 같은 이름의 파일을 만나면 붙이는 임의 문자(_AbC1234)도 뺀다.
    s = re.sub(r'\.[0-9a-f]{8}(?=\.)', '', s)
    return re.sub(r'_[A-Za-z0-9]{7}(?=\.\w+(?:$|"|\'|\?))', '', s)


def scrub(obj):
    """API 응답에서 실행마다 바뀌는 것(시각 키, 임의 파일 이름 문자)을 정리한다."""
    if isinstance(obj, dict):
        return {k: scrub(v) for k, v in obj.items() if not k.endswith('_at')}
    if isinstance(obj, list):
        return [scrub(v) for v in obj]
    if isinstance(obj, str):
        return strip_hash(obj)
    return obj


def images(html):
    """보이는 이미지: 변환 규칙이 드러나는 파일 이름만(주소의 앞부분은 뺀다)."""
    raw = html if isinstance(html, str) else ''
    srcs = re.findall(r'<img[^>]+src="([^"]+)"', raw)
    srcs += re.findall(r"url\('([^']+)'\)", raw)
    return [strip_hash(s.split('/')[-1]) for s in srcs]


def snap(response):
    html = response.content.decode('utf-8')
    return {'status': response.status_code, 'lines': lines(html), 'links': links(html)}


class FixedTime:
    """locations 의 datetime.now() 만 고정한다."""

    def __init__(self, *args):
        self.moment = real_datetime(*args)

    def __enter__(self):
        moment = self.moment

        class _DT(real_datetime):
            @classmethod
            def now(cls, tz=None):
                return moment

        self._p = mock.patch('bakerydemo.locations.models.datetime', _DT)
        self._p.start()
        return self

    def __exit__(self, *exc):
        self._p.stop()


# ---- 데이터 ------------------------------------------------------------------

def load_example_data():
    """원본 서버와 같은 예제 데이터(load_initial_data 와 같은 순서)."""
    try:
        from wagtail.models import Page, Site
    except ImportError:  # 옛 판
        from wagtail.core.models import Page, Site

    src = FIXTURES_DIR / 'media'
    for path in src.rglob('*'):
        if path.is_file():
            dest = Path(_MEDIA) / path.relative_to(src)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(path, dest)
    Site.objects.filter(hostname='localhost').delete()
    Page.objects.filter(title='Welcome to your new Wagtail site!').delete()
    call_command('loaddata', str(FIXTURES_DIR / 'bakerydemo.json'), verbosity=0)


def add_extra_data():
    """keep.md 의 값을 채우려고 더하는 데이터. 원본 캡처와 이후 실행에서 똑같다."""
    from wagtail.contrib.redirects.models import Redirect
    from wagtail.documents.models import Document

    from bakerydemo.blog.models import BlogPage
    from bakerydemo.breads.models import BreadIngredient, BreadPage

    Document.objects.create(title='Menu sample', file=ContentFile(b'hello bakery\n', name='menu-sample.txt'))
    Redirect.objects.create(old_path='/old-menu', redirect_link='/breads/')

    bagel = BreadPage.objects.get(slug='bagel')
    extra1 = bagel.copy(update_attrs={'title': 'Extra Bread 1', 'slug': 'extra-bread-1'})
    extra2 = bagel.copy(update_attrs={'title': 'Extra Bread 2', 'slug': 'extra-bread-2'})
    ingredients = [BreadIngredient.objects.create(name='Extra ingredient %d' % i) for i in range(1, 6)]
    extra1.ingredients.set(ingredients)
    extra1.save()
    BreadPage.objects.filter(pk=extra2.pk).update(origin=None, bread_type=None)

    wild = BlogPage.objects.get(slug='wild-yeast')
    wild.copy(update_attrs={'title': 'Hidden Draft Post', 'slug': 'hidden-draft-post', 'live': False})
    call_command('update_index', verbosity=0)


@override_settings(MEDIA_ROOT=_MEDIA, ALLOWED_HOSTS=['*'])
class FeatureCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_example_data()
        add_extra_data()

    # 기대값
    def expect(self, key, observed):
        observed = json.loads(json.dumps(observed, ensure_ascii=False))  # 순수 JSON 으로
        path = EXPECTED_DIR / ('%s.json' % key)
        if not path.exists():
            if CAPTURE:
                EXPECTED_DIR.mkdir(exist_ok=True)
                path.write_text(json.dumps(observed, ensure_ascii=False, indent=1, sort_keys=False) + '\n',
                                encoding='utf-8', newline='\n')
                return
            self.fail('기대값 파일이 없다: tests/expected/%s.json' % key)
        want = json.loads(path.read_text(encoding='utf-8'))
        self.assertEqual(observed, want)
