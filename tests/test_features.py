"""keep.md 의 한 줄 = 테스트 하나(ID 는 notes/keep.md 의 절.번호).

[원본 버그] 표시가 있는 테스트는 「옳은 동작」이 아니라 2022 원본의 「지금 동작」을 지킨다.
☰ 단추(1.4) · 관리자 화면(9.5) · 운영 검색엔진(5.6)은 Django 테스트로 확인할 수 없어 뺀다(harness/CONTRACT.md).
"""
import re
from django.core import mail
from django.test import Client

try:
    from wagtail.models import Page
except ImportError:  # 옛 판
    from wagtail.core.models import Page
from wagtail.documents.models import Document
from wagtail.images.models import Image
try:
    from wagtail.contrib.search_promotions.models import Query
except ImportError:  # 옛 판
    from wagtail.search.models import Query

from .support import FeatureCase, FixedTime, images, lines, links, scrub, snap, strip_hash

SECTIONS = ['/', '/breads/', '/locations/', '/blog/', '/gallery/', '/contact-us/', '/about/']
MONDAY = (2026, 12, 7)  # 월요일


def _get(case, url, **kw):
    return case.client.get(url, **kw)


class Menu(FeatureCase):
    def test_1_1_menu_links(self):
        r = _get(self, '/')
        menu = links(r.content.decode(), within='#main-navigation')
        result = {'menu': menu, 'logo': links(r.content.decode(), within='.header')[0]}
        result['targets'] = {href: [_get(self, href).status_code, lines(_get(self, href).content.decode())[0:1]]
                             for _, href in menu}
        self.expect('1_1', result)

    def test_1_2_active(self):
        out = {}
        for url in SECTIONS:
            html = _get(self, url).content.decode()
            out[url] = re.findall(r'<li class="[^"]*active[^"]*">\s*<a[^>]*>(.*?)</a>', html, re.S)
        self.expect('1_2', {k: [' '.join(x.split()) for x in v] for k, v in out.items()})

    def test_1_3_dropdown(self):
        from bakerydemo.breads.models import BreadsIndexPage  # noqa
        Page.objects.filter(slug='bagel').update(show_in_menus=True)
        html = _get(self, '/').content.decode()
        self.expect('1_3', {'has_submenu': 'has-submenu' in html or 'dropdown' in html,
                            'menu': links(html, within='#main-navigation')})

    def test_1_5_search_box(self):
        out = {}
        for url in SECTIONS + ['/blog/tags/yeast/', '/search/?q=bread', '/breads/bagel/']:
            html = _get(self, url).content.decode()
            m = re.search(r'<form action="([^"]*)" method="([^"]*)" class="search"', html)
            names = re.findall(r'<input name="(\w+)" type="text" placeholder="Search the site"', html)
            out[url] = [m.groups() if m else None, names]
        r = _get(self, '/search?q=bread')
        out['/search?q=bread'] = [r.status_code, r.get('Location')]
        self.expect('1_5', out)

    def test_1_6_footer(self):
        html = _get(self, '/').content.decode()
        self.expect('1_6', {'lines': lines(html)[-12:], 'links': links(html, within='footer')})

    def test_1_7_error_pages(self):
        r404 = _get(self, '/no-such-page/')
        from django.template.loader import render_to_string
        self.expect('1_7', {'404': snap(r404), '500': lines(render_to_string('500.html'))})

    def test_1_8_sitemap(self):
        r = _get(self, '/sitemap.xml')
        self.expect('1_8', {'status': r.status_code, 'loc': re.findall(r'<loc>(.*?)</loc>', r.content.decode())})

    def test_1_9_documents(self):
        doc = Document.objects.get(title='Menu sample')
        r = _get(self, doc.url)
        self.assertEqual(r.status_code, 200, doc.url)
        self.expect('1_9', {'status': r.status_code, 'body': b''.join(r.streaming_content).decode(),
                            'disposition': strip_hash(r.get('Content-Disposition')), 'type': r.get('Content-Type')})

    def test_1_10_redirect(self):
        r = _get(self, '/old-menu')
        self.expect('1_10', {'status': r.status_code, 'to': r.get('Location')})


class Blog(FeatureCase):
    TAGS = ['yeast', 'fermentation', 'baking', 'sandwich', 'dessert', 'pie', 'nothing']

    def test_2_1_order(self):
        r = _get(self, '/blog/')
        self.expect('2_1', {'links': [x for x in links(r.content.decode()) if x[1].startswith('/blog/')]})

    def test_2_2_cards(self):
        self.expect('2_2', snap(_get(self, '/blog/')))

    def test_2_3_tags(self):
        html = _get(self, '/blog/').content.decode()
        self.expect('2_3', {'tags': [x for x in links(html) if 'tags' in x[1]]})

    def test_2_4_tag_filter(self):  # [원본 버그] 태그 화면의 머리말과 태그 목록 처리는 현재 동작 그대로
        self.expect('2_4', {t: snap(_get(self, '/blog/tags/%s/' % t, follow=False)) for t in self.TAGS[:-1]})

    def test_2_5_post_tags(self):
        out = {}
        for p in ['wild-yeast', 'bread-circuses', 'icelandic-baking', 'joy-baking-soda', 'sliced-bread', 'desserts-benefits']:
            html = _get(self, '/blog/%s/' % p).content.decode()
            out[p] = [x for x in links(html) if 'tags' in x[1]]
        self.expect('2_5', out)

    def test_2_6_unknown_tag(self):
        r = _get(self, '/blog/tags/nothing/', follow=True)
        self.expect('2_6', {'chain': r.redirect_chain, 'snap': snap(r)})

    def test_2_7_empty(self):
        from bakerydemo.blog.models import BlogPage
        BlogPage.objects.update(live=False)
        Page.objects.filter(slug__in=[]).update()
        self.expect('2_7', snap(_get(self, '/blog/')))

    def test_2_8_post_detail(self):
        out = {}
        for p in ['wild-yeast', 'bread-circuses', 'icelandic-baking', 'joy-baking-soda', 'sliced-bread', 'desserts-benefits']:
            r = _get(self, '/blog/%s/' % p)
            out[p] = {'snap': snap(r), 'images': images(r.content.decode())}
        self.expect('2_8', out)


class Breads(FeatureCase):
    def test_3_1_pagination(self):
        out = {}
        for q in ['', '?page=1', '?page=2', '?page=3', '?page=abc', '?page=999', '?page=0']:
            r = _get(self, '/breads/' + q)
            out[q or 'none'] = {'status': r.status_code,
                                'breads': [x for x in links(r.content.decode()) if x[1].startswith('/breads/') and x[1] != '/breads/']}
        self.expect('3_1', out)

    def test_3_2_origin_type(self):
        out = {}
        for s in ['anadama-bread', 'anpan', 'bammy', 'bazin', 'extra-bread-2']:
            out[s] = lines(_get(self, '/breads/%s/' % s).content.decode())
        self.expect('3_2', out)

    def test_3_3_detail(self):
        out = {}
        for s in ['extra-bread-1', 'bagel', 'anadama-bread']:
            r = _get(self, '/breads/%s/' % s)
            out[s] = {'snap': snap(r), 'images': images(r.content.decode())}
        self.expect('3_3', out)

    def test_3_4_home_breads(self):
        html = _get(self, '/').content.decode()
        self.expect('3_4', {'links': [x for x in links(html) if x[1].startswith('/breads/')]})


class Locations(FeatureCase):
    SLUGS = ['new-york', 'reykjavik', 'london', 'wellington', 'hofn', 'akranes']

    def test_4_1_list(self):
        self.expect('4_1', snap(_get(self, '/locations/')))

    def test_4_2_hours(self):
        out = {}
        for s in self.SLUGS:
            out[s] = snap(_get(self, '/locations/%s/' % s))
        self.expect('4_2', out)

    def _status(self, moment):
        out = {}
        with FixedTime(*moment):
            for s in self.SLUGS:
                out[s] = [l for l in lines(_get(self, '/locations/%s/' % s).content.decode())
                          if re.search(r'open|closed', l, re.I)]
            out['index'] = [l for l in lines(_get(self, '/locations/').content.decode())
                            if re.search(r'open|closed', l, re.I)]
        return out

    def test_4_3_open_status(self):  # [원본 버그] 화·목은 요일 약어가 달라 늘 닫힘으로 나올 수 있다
        out = {}
        for day in range(7):
            out['day%d' % day] = self._status((2026, 12, 7 + day, 12, 0))
        self.expect('4_3', out)

    def test_4_4_time_edges(self):  # [원본 버그] closed 표시를 보지 않는다
        out = {}
        for hm in [(7, 59), (8, 0), (8, 1), (17, 59), (18, 0), (18, 1), (20, 0), (22, 0), (22, 1)]:
            out['%02d:%02d' % hm] = self._status((2026, 12, 7, hm[0], hm[1]))
        self.expect('4_4', out)

    def test_4_5_address_map(self):
        out = {}
        for s in self.SLUGS:
            html = _get(self, '/locations/%s/' % s).content.decode()
            out[s] = {'lines': lines(html),
                      'latlng': re.findall(r'lat:\s*([-\d.]+),\s*lng:\s*([-\d.]+)', html)[:1]}
        self.expect('4_5', out)

    def test_4_6_home_locations(self):
        html = _get(self, '/').content.decode()
        self.expect('4_6', {'links': [x for x in links(html) if x[1].startswith('/locations/')]})


class Search(FeatureCase):
    QUERIES = ['bread', 'bread circus', 'london', 'yeast', 'chocolate', 'icelandic', 'zzzznothing']

    def test_5_1_results(self):
        out = {}
        for q in self.QUERIES:
            html = _get(self, '/search/', data={'q': q}).content.decode()
            out[q] = [x for x in links(html) if x[1].startswith('/') and not x[1].startswith('/search')][8:]
        self.expect('5_1', out)

    def test_5_2_line_format(self):  # [원본 버그] 빵 결과만 종류 표기가 다르다
        out = {}
        for q in ['london', 'bagel', 'yeast']:
            out[q] = snap(_get(self, '/search/', data={'q': q}))
        self.expect('5_2', out)

    def test_5_3_pagination(self):
        out = {}
        for q in ['', '&page=1', '&page=2', '&page=abc', '&page=999']:
            r = _get(self, '/search/?q=bread' + q)
            out[q or 'none'] = snap(r)
        self.expect('5_3', out)

    def test_5_4_empty(self):
        self.expect('5_4', {'none': snap(_get(self, '/search/')),
                            'blank': snap(_get(self, '/search/', data={'q': ''})),
                            'zero': snap(_get(self, '/search/', data={'q': 'zzzznothing'}))})

    def test_5_5_hits(self):
        def hits():
            return {q.query_string: q.daily_hits.count() and sum(h.hits for h in q.daily_hits.all())
                    for q in Query.objects.order_by('query_string')}
        before = hits()
        _get(self, '/search/', data={'q': 'london'})
        _get(self, '/search/', data={'q': 'london'})
        _get(self, '/search/', data={'q': 'newword'})
        self.expect('5_5', {'before': before, 'after': hits()})


class Contact(FeatureCase):
    DATA = {'subject': 'Hello', 'your_name': 'Kim', 'your_email': 'kim@example.com', 'body': 'Nice bread'}

    def _purpose(self):
        html = _get(self, '/contact-us/').content.decode()
        return re.findall(r'<option value="([^"]*)"', html)

    def test_6_1_form(self):
        self.expect('6_1', {'snap': snap(_get(self, '/contact-us/')), 'purpose': self._purpose(),
                            'names': re.findall(r'name="(\w+)"', _get(self, '/contact-us/').content.decode())})

    def test_6_2_errors(self):  # [원본 버그] 제목(subject) 필드의 오류만 화면에 나온다
        r = self.client.post('/contact-us/', {})
        self.expect('6_2', snap(r))

    def _post(self, client=None):
        data = dict(self.DATA, purpose=self._purpose()[-1])
        return (client or self.client).post('/contact-us/', data)

    def test_6_3_thanks(self):
        self.expect('6_3', snap(self._post()))

    def test_6_4_mail(self):
        self._post()
        self.expect('6_4', [{'subject': m.subject, 'to': m.to, 'body': m.body, 'from': m.from_email}
                            for m in mail.outbox])

    def test_6_5_csrf(self):
        c = Client(enforce_csrf_checks=True)
        data = dict(self.DATA, purpose=self._purpose()[-1])
        bad = c.post('/contact-us/', data)
        page = c.get('/contact-us/')
        token = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', page.content.decode()).group(1)
        good = c.post('/contact-us/', dict(data, csrfmiddlewaretoken=token))
        self.expect('6_5', {'without': bad.status_code, 'with': good.status_code, 'with_lines': lines(good.content.decode())})


class Pages(FeatureCase):
    def test_7_1_home(self):
        r = _get(self, '/')
        self.expect('7_1', {'snap': snap(r), 'images': images(r.content.decode())})

    def test_7_2_gallery(self):
        r = _get(self, '/gallery/')
        self.expect('7_2', {'snap': snap(r), 'images': images(r.content.decode())})

    def test_7_3_standard(self):
        r = _get(self, '/about/')
        self.expect('7_3', {'snap': snap(r), 'images': images(r.content.decode())})

    def test_7_4_renditions(self):
        out = {}
        for url in SECTIONS + ['/breads/bagel/', '/blog/wild-yeast/', '/locations/reykjavik/']:
            out[url] = images(_get(self, url).content.decode())
        self.expect('7_4', out)

    def test_7_5_languages(self):
        out = {}
        for url in ['/', '/breads/', '/blog/']:
            html = _get(self, url).content.decode()
            out[url] = {'lang': re.findall(r'<html[^>]*lang="([^"]*)"', html),
                        'alternates': re.findall(r'<link[^>]*hreflang="([^"]*)"[^>]*href="([^"]*)"', html)}
        self.expect('7_5', out)


class Api(FeatureCase):
    def _json(self, url):
        r = _get(self, url)
        return {'status': r.status_code, 'json': scrub(r.json())}

    def test_8_1_list(self):
        self.expect('8_1', self._json('/api/v2/pages/'))

    def test_8_2_detail(self):
        ids = {}
        for model, slug in [('home.HomePage', 'home'), ('breads.BreadPage', 'bagel'), ('blog.BlogPage', 'wild-yeast'),
                            ('locations.LocationPage', 'reykjavik'), ('base.FormPage', 'contact-us'),
                            ('base.GalleryPage', 'gallery'), ('base.StandardPage', 'about')]:
            ids[slug] = Page.objects.get(slug=slug).pk
        self.expect('8_2', {s: self._json('/api/v2/pages/%d/' % i) for s, i in ids.items()})

    def test_8_3_images_documents(self):
        self.expect('8_3', {'images': self._json('/api/v2/images/'), 'documents': self._json('/api/v2/documents/'),
                            'image': self._json('/api/v2/images/9/')})

    def test_8_4_query(self):
        out = {}
        for q in ['?type=blog.BlogPage&fields=date_published,tags',
                  '?type=breads.BreadPage&fields=origin,bread_type&limit=3&offset=2',
                  '?order=-title&limit=5', '?search=bread', '?slug=bagel', '?child_of=3', '?fields=*&limit=2',
                  '?type=nothing.Nothing']:
            out[q] = self._json('/api/v2/pages/' + q)
        self.expect('8_4', out)

    def test_8_5_urls(self):
        img = self._json('/api/v2/images/9/')['json']['meta']
        doc = self._json('/api/v2/documents/%d/' % Document.objects.get(title='Menu sample').pk)['json']['meta']
        self.expect('8_5', {'image': {k: img.get(k) for k in ('type', 'detail_url', 'download_url')},
                            'document': {k: doc.get(k) for k in ('type', 'detail_url', 'download_url')}})

    def test_8_6_ids(self):
        self.expect('8_6', {'pages': {p.pk: p.title for p in Page.objects.order_by('pk')},
                            'images': {i.pk: i.title for i in Image.objects.order_by('pk')}})


class Data(FeatureCase):
    def test_9_1_tree(self):
        self.expect('9_1', [[p.depth, p.path, p.slug, p.title, p.live]
                            for p in Page.objects.order_by('path')])

    def test_9_2_streamfield(self):
        out = {}
        for p in Page.objects.live().order_by('path'):
            if p.depth < 3:
                continue
            out[p.url_path] = lines(_get(self, p.url_path.replace('/home/', '/', 1)).content.decode())
        self.expect('9_2', out)

    def test_9_3_images(self):
        import os
        from django.conf import settings
        self.expect('9_3', [[i.pk, i.title, i.width, i.height, i.file.name, i.file_size,
                             i.focal_point_x, i.focal_point_y, os.path.exists(os.path.join(settings.MEDIA_ROOT, i.file.name))]
                            for i in Image.objects.order_by('pk')])

    def test_9_4_values(self):
        from taggit.models import Tag
        from bakerydemo.base.models import People
        from bakerydemo.breads.models import BreadIngredient, BreadPage, BreadType, Country
        from bakerydemo.locations.models import LocationPage
        self.expect('9_4', {
            'tags': list(Tag.objects.order_by('pk').values_list('name', flat=True)),
            'people': [[p.first_name, p.last_name, p.job_title] for p in People.objects.order_by('pk')],
            'ingredients': list(BreadIngredient.objects.order_by('pk').values_list('name', flat=True)),
            'countries': list(Country.objects.order_by('pk').values_list('title', flat=True)),
            'types': list(BreadType.objects.order_by('pk').values_list('title', flat=True)),
            'breads': [[b.title, b.origin and b.origin.title, b.bread_type and b.bread_type.title,
                        list(b.ingredients.values_list('name', flat=True))] for b in BreadPage.objects.order_by('path')],
            'hours': {l.slug: [[h.day, str(h.opening_time), str(h.closing_time), h.closed] for h in l.hours_of_operation.all()]
                      for l in LocationPage.objects.order_by('path')},
        })
