#!/usr/bin/env python3
"""Step 1 – turn the downloaded live-site HTML (WordPress) into clean, local content.json.

Usage:  python3 _tools/extract.py <folder-with-downloaded-pages>
The folder must contain <slug>.html for each page and postsfull.json (WP REST posts).
Links are rewritten to local pages and images to assets/uploads/. '{{R}}' marks the
site-root prefix, filled in by build.py per page depth.
"""
import html, json, os, re, sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = sys.argv[1]

PAGE_SLUGS = """about accessibility advanced-technology anxiety-free-dentistry appointments community-outreach
contact cosmetic-dentistry covid-19 dental-implants dentures educational-videos family-dentistry financial
general-dentistry gum-therapy hiring-info laughing-gas media meet-the-doctor new-patients office-tour
oral-cancer-screening orthodontics patient-forms pediatric-dentistry privacy-policy reviews root-canal-therapy
services terms-and-conditions sitemap""".split()

posts_raw = json.load(open(os.path.join(SRC, 'postsfull.json'), encoding='utf8'))
POST_SLUGS = {p['slug'] for p in posts_raw}
unknown = set()

VOID = {'img', 'br', 'hr', 'input', 'source', 'meta', 'link', 'col', 'area', 'wbr', 'track', 'embed', 'param'}


class Node:
    def __init__(self, tag, attrs, parent):
        self.tag, self.attrs, self.children, self.parent = tag, dict(attrs), [], parent


class TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node('root', [], None)
        self.cur = self.root

    def handle_starttag(self, t, a):
        n = Node(t, a, self.cur)
        self.cur.children.append(n)
        if t not in VOID:
            self.cur = n

    def handle_startendtag(self, t, a):
        self.cur.children.append(Node(t, a, self.cur))

    def handle_endtag(self, t):
        n = self.cur
        while n is not self.root and n.tag != t:
            n = n.parent
        if n is not self.root:
            self.cur = n.parent

    def handle_data(self, d):
        self.cur.children.append(d)


def parse(s):
    tb = TreeBuilder()
    tb.feed(s)
    return tb.root


def find(n, pred):
    if isinstance(n, str):
        return None
    if pred(n):
        return n
    for c in n.children:
        r = find(c, pred)
        if r is not None:
            return r
    return None


def link(h):
    h = html.unescape(h or '').strip()
    if not h:
        return '#'
    if h.startswith('tel:'):
        return 'tel:+12514946187'
    if h.startswith(('mailto:', '#', 'sms:')):
        return h
    if h.startswith('//'):
        return 'https:' + h
    m = re.match(r'^(?:https?://(?:www\.)?smilecentermobile\.com)?(/[^#?]*)?', h)
    if h.startswith('http') and 'smilecentermobile.com' not in h:
        return h
    path = (m.group(1) if m else None) or '/'
    if path.startswith('/wp-content/uploads/'):
        p = re.sub(r'-\d+x\d+(\.\w+)$', r'\1', path[len('/wp-content/uploads/'):])
        return '{{R}}assets/uploads/' + p
    slug = path.strip('/')
    if slug.startswith('specialty/'):  # old URLs used inside blog posts
        slug = slug.split('/')[1].replace('-mobile-al', '')
        slug = {'fastbraces': 'orthodontics'}.get(slug, slug)
    if slug == '':
        return '{{R}}index.html'
    if slug in PAGE_SLUGS:
        return '{{R}}' + slug + '.html'
    if slug in POST_SLUGS:
        return '{{R}}blog/' + slug + '.html'
    if slug.startswith('category/blog') or slug == 'blog':
        return '{{R}}blog.html'
    unknown.add(h)
    return '{{R}}index.html'


def esc(s):
    return html.escape(s, quote=False)


def text_of(n):
    if isinstance(n, str):
        return n
    return ''.join(text_of(c) for c in n.children)


CLS = {'dm-service-section': 'blk', 'dm-flex': 'row', 'dm-half': 'col-2', 'dm-third': 'col-3', 'dm-full': 'col-1'}
DROP = {'script', 'style', 'link', 'noscript', 'kbd', 'form', 'button', 'svg', 'input', 'select', 'textarea', 'label'}
KEEP = {'h2', 'h3', 'h4', 'h5', 'h6', 'ul', 'ol', 'li', 'strong', 'b', 'em', 'br', 'hr', 'table', 'tr', 'td',
        'th', 'tbody', 'thead', 'blockquote', 'figure', 'figcaption'}


def out(n):
    if isinstance(n, str):
        return esc(n)
    t, a = n.tag, n.attrs
    cls = (a.get('class') or '').split()
    if t in DROP:
        return ''
    if t == 'i':
        return '' if any(c.startswith('fa') for c in cls) else '<em>' + ''.join(out(c) for c in n.children) + '</em>'
    if t == 'img':
        src = link(a.get('src'))
        alt = esc(a.get('alt') or '').replace('"', '&quot;').strip()
        return f'<img src="{src}" alt="{alt}" loading="lazy">'
    if t == 'video':
        src = a.get('src')
        s = find(n, lambda x: x.tag == 'source')
        if s is not None:
            src = s.attrs.get('src')
        src = re.sub(r'\?.*$', '', src or '')
        return f'<div class="video"><video controls preload="metadata" playsinline src="{link(src)}"></video></div>'
    if t == 'iframe':
        src = link(a.get('src'))
        title = esc(a.get('title') or 'Embedded video').replace('"', '&quot;')
        return (f'<div class="embed"><iframe src="{src}" title="{title}" loading="lazy" allowfullscreen '
                f'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"></iframe></div>')
    inner = ''.join(out(c) for c in n.children)
    if t == 'div':
        if 'wp-video' in cls:
            return inner
        mapped = [CLS[c] for c in cls if c in CLS]
        if not mapped:
            return inner
        if not re.sub(r'<[^>]+>|\s', '', inner) and not re.search(r'<(img|iframe|video)', inner):
            return ''
        return f'<div class="{" ".join(mapped)}">{inner}</div>'
    if t == 'p':
        if not text_of(n).strip() and not re.search(r'<(img|iframe|video|a )', inner):
            return ''
        return f'<p>{inner.strip()}</p>'
    if t == 'a':
        href = a.get('href')
        if not href and not inner.strip():
            return ''
        h = link(href)
        extra = ' class="btn btn-primary"' if 'btn' in cls else ''
        if h.startswith('http'):
            extra += ' target="_blank" rel="noopener"'
        if 'pdffiller' in ' '.join(cls):
            extra = ' class="btn btn-navy" target="_blank" rel="noopener"'
        return f'<a href="{h}"{extra}>{inner.strip()}</a>'
    if t in KEEP:
        if t in ('ul', 'ol') and not inner.strip():
            return ''
        return f'<{t}>{inner}</{t}>' if t not in ('br', 'hr') else f'<{t}>'
    return inner


def tidy(s):
    s = re.sub(r'<p>\s*</p>', '', s)
    s = re.sub(r'\n\s*\n+', '\n', s)
    return s.strip()


pages = {}
for slug in PAGE_SLUGS:
    f = os.path.join(SRC, slug + '.html')
    if not os.path.exists(f):
        continue
    raw = open(f, encoding='utf8').read()
    root = parse(raw)
    h1 = find(root, lambda x: x.tag == 'h1' and 'page-title' in x.attrs.get('class', ''))
    title = text_of(h1).strip() if h1 else slug.replace('-', ' ').title()
    pc = find(root, lambda x: x.tag == 'div' and x.attrs.get('class') == 'post-content')
    body = tidy(''.join(out(c) for c in pc.children)) if pc is not None else ''
    desc = re.search(r'<meta name="description" content="([^"]*)"', raw)
    pages[slug] = {'title': title, 'html': body, 'desc': html.unescape(desc.group(1)) if desc else ''}

posts = []
for p in posts_raw:
    root = parse(p['content']['rendered'])
    body = tidy(''.join(out(c) for c in root.children))
    m = re.search(r'<img src="([^"]+)"', body)
    image = m.group(1) if m else ''
    body = re.sub(r'^\s*<p>\s*<img[^>]+>\s*</p>', '', body, count=1)  # featured image shown separately
    ex = html.unescape(re.sub(r'<[^>]+>', '', p['excerpt']['rendered'])).strip()
    ex = re.sub(r'\s*\[?(&hellip;|…)\]?\s*$', '…', ex)
    posts.append({'slug': p['slug'], 'title': html.unescape(p['title']['rendered']), 'date': p['date'][:10],
                  'html': body, 'image': image, 'excerpt': ex})

# Google reviews shown on the live Reviews page (Trustindex widget)
rv = open(os.path.join(SRC, 'reviews.html'), encoding='utf8').read()
reviews = [{'name': html.unescape(n).strip(), 'text': html.unescape(re.sub(r'<[^>]+>', ' ', t)).strip()}
           for n, t in re.findall(r'<div class="ti-name">\s*(.*?)\s*</div>.*?<!-- R-CONTENT -->(.*?)<!-- R-CONTENT -->', rv, re.S)]
count = re.search(r'Based on <strong>([\d,]+) reviews', rv)

json.dump({'pages': pages, 'posts': posts, 'reviews': reviews,
           'review_count': count.group(1) if count else ''},
          open(os.path.join(HERE, 'content.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(f'pages={len(pages)} posts={len(posts)} reviews={len(reviews)} count={count.group(1) if count else "?"}')
if unknown:
    print('Unmapped internal links (sent to home):', *sorted(unknown), sep='\n  ')
