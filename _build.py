"""Build Paul's blog from posts/*.md and en/posts/*.md. Run from repo root."""
import datetime as dt
import re
import shutil
import xml.etree.ElementTree as ET
from copy import deepcopy
from email.utils import format_datetime
from pathlib import Path
from urllib.parse import quote

import yaml
from bs4 import BeautifulSoup
from markdown_it import MarkdownIt

SITE = 'https://paul.loc.cc'
OUT = Path('_site')
MD = MarkdownIt('commonmark', {'html': False}).enable(['table', 'strikethrough'])
ET.register_namespace('atom', 'http://www.w3.org/2005/Atom')
ET.register_namespace('', 'http://www.sitemaps.org/schemas/sitemap/0.9')


def parse(file):
    raw = file.read_text(encoding='utf-8-sig')
    meta = {}
    if raw.startswith('---\n'):
        _, header, raw = re.split(r'^---[ \t]*$', raw, maxsplit=2, flags=re.M)
        meta = yaml.safe_load(header) or {}
    if meta.get('draft') or file.stem.startswith('_'):
        return
    heading = re.match(r'^\s*#\s+([^\n]+)', raw)
    title = str(meta.get('title') or (heading and heading[1]) or file.stem).strip()
    if heading and title == heading[1].strip():
        raw = raw[heading.end():]
    date = dt.date.fromisoformat(str(meta.get('date') or file.stem[:10])[:10])
    tags = meta.get('tags') or meta.get('tag') or ''
    tag = str(tags[0] if isinstance(tags, list) else tags)
    slug = str(meta.get('slug') or file.stem)
    if not re.fullmatch(r'[\w-][\w .-]*', slug) or slug.lower() == 'hello':
        raise ValueError('Choose a unique slug using letters, numbers, spaces, - or _')
    return slug, title, date, tag, raw, meta.get('description')


def render(en, post, url, translated):
    slug, title, date, tag, raw, summary = post
    prefix = 'en/' if en else ''
    page = BeautifulSoup(Path(prefix + 'posts/hello.html').read_text(), 'html.parser')
    other = '/posts/hello.html' if en else '/en/posts/hello.html'
    for el in page.select('[href], meta[content]'):
        attr = 'href' if el.has_attr('href') else 'content'
        if el[attr].removeprefix(SITE) == other and not translated:
            if el.name == 'link':
                el.decompose()
            else:
                el[attr] = '/' if en else '/en/'
        elif el[attr].endswith('/posts/hello.html'):
            el[attr] = el[attr].replace('hello.html', quote(slug) + '.html')
    page.title.string = title + " · Paul's Blog"
    page.select_one('.doc-title').string = title
    time = page.select_one('.doc-meta time')
    time['datetime'] = date.isoformat()
    time.string = date.strftime('%B %-d, %Y') if en else f'{date.year}年{date.month}月{date.day}日'
    page.select_one('.doc-tag').string = tag
    prose = page.select_one('.prose')
    prose.clear()
    prose.append(BeautifulSoup(MD.render(raw), 'html.parser'))
    for link in prose.select('a[href]'):
        link['href'] = re.sub(r'^((?:\./)?[^/:?#]+)\.md(?=#|$)', r'\1.html', link['href'])
    summary = str(summary or prose.get_text(' ', strip=True)[:150] or title)
    for key, value in [('og:title', title), ('twitter:title', title),
                       ('description', summary), ('og:description', summary),
                       ('twitter:description', summary), ('article:tag', tag),
                       ('article:published_time', date.isoformat())]:
        for el in page.select(f'meta[property="{key}"],meta[name="{key}"]'):
            el['content'] = value
    style = page.new_tag('style')
    style.string = '.prose img{max-width:100%;height:auto}.prose pre,.prose table{display:block;overflow:auto}.prose td,.prose th{padding:.35em .65em;border:1px solid currentColor}.prose{overflow-wrap:anywhere}'
    page.head.append(style)
    assert page.select_one('[rel=canonical]')['href'] == SITE + url
    (OUT / prefix / 'posts' / (slug + '.html')).write_text(str(page))
    return date, title, tag, url, summary


def archive(prefix, rows):
    en = bool(prefix)
    index = BeautifulSoup(Path(prefix + 'index.html').read_text(), 'html.parser')
    template = index.select_one('.year-group')
    item = template.select_one('.archive-item').extract()
    channel = ET.parse(prefix + 'feed.xml')
    rss = channel.find('channel')
    original = rss.find('item')
    rows.append((dt.date.fromisoformat(item.time['datetime']), original.findtext('title'),
                 original.findtext('category'), item.a['href'], original.findtext('description')))
    rss.remove(original)
    groups = {}
    for date, title, tag, url, summary in sorted(rows, reverse=True):
        year = str(date.year)
        if year not in groups:
            group = deepcopy(template)
            if groups:
                del group['id']
            group['aria-labelledby'] = group.h2['id'] = 'year-' + year
            for span in group.h2.select('span'):
                span.string = span.text.replace('2026', year)
            template.insert_before(group)
            groups[year] = group.ol
        li = deepcopy(item)
        li.a['href'] = url
        li.select_one('.archive-title').string = title
        li.select_one('.archive-tag').string = tag
        li.time['datetime'] = li.time['title'] = date.isoformat()
        hidden = li.time.span.extract()
        hidden.string = ', ' + year if en else year + '年'
        li.time.string = date.strftime('%b %-d') if en else f'{date.month}月{date.day}日'
        li.time.insert(1 if en else 0, hidden)
        groups[year].append(li)
        stamp = format_datetime(dt.datetime.combine(date, dt.time(), dt.timezone(dt.timedelta(hours=8))))
        if rss.find('item') is None:
            rss.find('lastBuildDate').text = stamp
        entry = ET.SubElement(rss, 'item')
        for key, val in [('title', title), ('link', SITE + url), ('guid', SITE + url),
                         ('pubDate', stamp), ('category', tag), ('description', summary)]:
            ET.SubElement(entry, key).text = val
    template.decompose()
    (OUT / prefix / 'index.html').write_text(str(index))
    channel.write(OUT / prefix / 'feed.xml', encoding='utf-8', xml_declaration=True)


def build():
    OUT.mkdir(exist_ok=False)
    for name in ['favicon.svg', 'robots.txt', 'CNAME']:
        shutil.copy(name, OUT)
    shutil.copytree('assets', OUT / 'assets')
    posts = {}
    for prefix in ['', 'en/']:
        (OUT / prefix / 'posts').mkdir(parents=True)
        for name in ['about.html', '404.html', 'posts/hello.html']:
            shutil.copy(prefix + name, OUT / prefix / name)
        for file in sorted(Path(prefix + 'posts').glob('*.md')):
            print('Reading', file, flush=True)
            post = parse(file)
            if post:
                key = (prefix, post[0])
                if key in posts:
                    raise ValueError(f'Duplicate slug: {key}')
                posts[key] = post
    tree = ET.parse('sitemap.xml')
    root = tree.getroot()
    ns = root.tag.removesuffix('urlset')
    for prefix in ['', 'en/']:
        rows = []
        for (lang, slug), post in posts.items():
            if lang != prefix:
                continue
            url = '/' + prefix + 'posts/' + quote(slug) + '.html'
            paired = ('en/' if not prefix else '', slug) in posts
            rows.append(render(bool(prefix), post, url, paired))
            entry = ET.SubElement(root, ns + 'url')
            ET.SubElement(entry, ns + 'loc').text = SITE + url
        archive(prefix, rows)
    tree.write(OUT / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
    print('Published Markdown posts:', len(posts))


if __name__ == '__main__':
    build()
