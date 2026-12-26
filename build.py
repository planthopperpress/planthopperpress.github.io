"""Build static pages from source/ using only the Python standard library."""
from pathlib import Path
from html import escape as esc
import json, os, re, sys
from urllib.parse import urlsplit

os.chdir(Path(__file__).resolve().parent)
src = Path('source')
base = os.getenv('SITE_URL', (src/'url.txt').read_text().strip()).rstrip('/')
if base and not re.fullmatch(r'https://[\w.-]+(/[\w.-]+)*',base):
    sys.exit('Use the full HTTPS site address, including any repository path.')
books = json.loads((src/'books.json').read_text())
brand = 'Planthopper Press'
nav = {'':'Home','about':'About','titles':'Titles','submissions':'Submissions','contact':'Contact Us'}
urls = []

def part(name):
    return (src/(name+'.html')).read_text()

def cover(book):
    return part(book['slug'])

def links(current, footer=False):
    items = {**nav, 'privacy':'Privacy'} if footer else nav
    result = []
    for path,label in items.items():
        if footer and not path:
            continue
        href = (path+'/' if path else '')+'index.html'
        active = ' aria-current="page"' if current==path else ''
        result.append(f'<a href="./{href}"{active}>{label}</a>')
    return '\n'.join(result)

def render(path,title,description,body,book=None):
    missing = path=='404'
    root = (base+'/' if base else './') if missing else '../'*len(path.split('/')) if path else './'
    target = Path('404.html') if missing else Path(path)/'index.html'
    target.parent.mkdir(parents=True,exist_ok=True)
    url = base+'/'+(path+'/' if path else '')
    if not missing:
        urls.append(url)
    label = esc(title+' | '+brand if title else brand)
    image = base+'/assets/social/'+(book['slug'] if book else 'press')+'.png'
    publisher = {'@type':'Organization','name':brand,'url':base+'/'}
    data = {'@context':'https://schema.org',**publisher}
    if book:
        data = {'@context':'https://schema.org','@type':'Book','name':title,
                'author':{'@type':'Person','name':book['author']},'publisher':publisher,
                'genre':book['genre'],'description':book['description'],'url':url,'image':image}
        for key,field in [('isbn','isbn'),('numberOfPages','pages'),('datePublished','publication_date')]:
            if book[field]:
                data[key]=book[field]
    meta = '<meta name="robots" content="noindex">' if missing else f'''<link rel="canonical" href="{url}">
<meta property="og:title" content="{label}">
<meta property="og:site_name" content="{brand}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:type" content="{'book' if book else 'website'}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{image}">
<meta property="og:image:alt" content="{label}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(data,ensure_ascii=False).replace('<','&lt;')}</script>'''
    header = f'''<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="frame header-inner">
<a class="brand-link" href="./index.html"><img src="./assets/planthopper-logo.svg" width="44" height="44" alt="">{brand}</a>
<nav aria-label="Main navigation">{links(path)}</nav></div></header>'''
    footer = f'''<footer class="site-footer"><div class="frame footer-inner">
<div><a class="footer-name" href="./index.html">{brand}</a>
<p>A boutique imprint for bold, unusual stories.</p><p>Seattle, Washington</p></div>
<div><nav aria-label="Footer">{links(path,True)}</nav><p>© 2026 Planthopper Press</p>
<p>As an Amazon Associate I earn from qualifying purchases.</p></div>
</div></footer>'''
    def relative(html):
        return html.replace('="./','="'+root)
    if '<form' in body:
        body=body.replace('</form>','<p class="notice"><a href="./privacy/index.html">How we use your information</a></p></form>')
    target.write_text(f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#f6f1e7">
<title>{label}</title>
<meta name="description" content="{esc(description)}">
{meta}
<link rel="icon" href="{root}assets/planthopper-logo.svg">
<link rel="stylesheet" href="{root}assets/styles.css">
<link rel="stylesheet" href="{root}assets/press.css">
<script defer src="{root}assets/form-config.js"></script>
<script defer src="{root}assets/forms.js"></script>
</head><body class="{'home' if not path else 'inside'}">
{relative(header)}
{relative(body)}
{relative(footer)}
</body></html>
''')

def purchase(b):
    url = b['purchase_url']
    if not url:
        return ''
    parsed = urlsplit(url)
    if parsed.scheme != 'https':
        raise ValueError('Use HTTPS for purchase links')
    amazon_hosts = ('amzn.to', 'link.amazon', 'www.amazon.com', 'amazon.com')
    if parsed.hostname in amazon_hosts:
        links = [(url, 'Buy Paperback' if b.get('kindle_url') else 'Buy on Amazon')]
        if b.get('kindle_url'):
            kindle = urlsplit(b['kindle_url'])
            if kindle.scheme != 'https' or kindle.hostname not in amazon_hosts:
                raise ValueError('Use an HTTPS Amazon link for Kindle')
            links.append((b['kindle_url'], 'Buy Kindle eBook'))
        buttons = '\n'.join(
            f'<a class="button button-primary" href="{esc(href)}" rel="sponsored nofollow" aria-describedby="affiliate-{b["slug"]}">{label}</a>'
            for href, label in links)
        return f'''<div class="amazon">
<div class="amazon-links">{buttons}</div>
<p id="affiliate-{b['slug']}">We may earn a small commission on qualifying Amazon purchases</p></div>'''
    return f'<a class="button button-primary" href="{esc(url)}">Buy the book</a>'

def shelf(items,home=False):
    cards=[]
    for b in items:
        state='soon' if b['status'].startswith('Coming') else 'past' if b['status'].startswith('Out') else 'now'
        label = 'Out of print' if home and state == 'past' else b['status']
        tag='h3' if home else 'h2'
        blurb='<p>'+esc(b.get('home_blurb', b['description']))+'</p>' if home else ''
        buy = purchase(b) if home else ''
        href = f"./titles/{b['slug']}/index.html"
        wrapper = 'div' if buy else 'a'
        target = '' if buy else f' href="{href}"'
        view = f'<a class="view-title" href="{href}">View title →</a>' if buy else '<span>View title →</span>'
        cards.append(f'''<li><{wrapper} class="book-link"{target}>
{cover(b)}
<div class="book-caption">
<small class="state {state}">{esc(label)}</small>
<{tag}>{esc(b['title'])}</{tag}>
<p class="author">by {esc(b['author'])}</p>
<p class="genre">{esc(b['genre'])}</p>{blurb}
{view}{buy}</div></{wrapper}></li>''')
    return '<ul class="catalog">'+ '\n'.join(cards)+'</ul>'

def detail(b):
    paragraphs = b['synopsis'] or [b['description']]
    description = ''.join(
        '<p>' + re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', esc(p)) + '</p>'
        for p in paragraphs)
    details = ''.join(f'<dt>{name}</dt><dd>{esc(str(b[field]))}</dd>' for field,name in
        [('publication_date','Publication date'),('isbn','ISBN'),('pages','Pages'),('formats','Formats'),('age','Reading age')] if b[field])
    actions=purchase(b)
    if b['sample_url']:
        if urlsplit(b['sample_url']).scheme!='https':
            raise ValueError('Use HTTPS links for samples')
        actions+=f'<a class="button button-primary" href="{esc(b["sample_url"])}">Read a sample</a>'
    if not b['purchase_url'] and b['status']=='Available':
        actions+='<button type="button" class="button" disabled>Purchase links coming soon</button>'
    actions+='<a href="./contact/index.html">Ask about this title →</a>'
    extra=''.join('<blockquote>'+esc(r)+'</blockquote>' for r in b['reviews'])
    if b['slug'] in ('supervillain','supervillain-2'):
        extra+='<p class="sequel"><a href="./index.html#release-alert">Get the <em>Supervillain 2</em> release alert →</a></p>'
    return f'''<main id="main" class="frame standard-page">
<a class="back-link" href="./titles/index.html">← All titles</a>
<div class="book-detail">{cover(b)}
<div class="book-detail-copy">
<p class="eyebrow">{esc(b['genre'])}</p>
<h1 class="page-heading">{esc(b['title'])}</h1>
<p class="intro">by {esc(b['author'])}</p>
<div class="synopsis">{description}</div>
<p class="availability">{esc(b['status'])}</p>
{'<dl>'+details+'</dl>' if details else ''}
<div class="actions">{actions}</div>{extra}</div></div></main>'''

future=[b for b in books if b['status'].startswith('Coming')]
backlist=[b for b in books if b not in future]
home='<main id="main" class="frame">'+part('hero')
for heading,items in [('Forthcoming',future),('Backlist',backlist)]:
    if items:
        home+=f'<section class="home-catalog"><h2 class="section-heading">{heading}</h2>'+shelf(items,True)+'</section>'
render('','','Discover bold, unusual fiction from Planthopper Press, a boutique Seattle imprint. Browse forthcoming books and our backlist.',home+part('signup')+'</main>')
render('titles','Titles','Explore books by '+', '.join(dict.fromkeys(b['author'] for b in books))+'.',
       '<main id="main" class="frame standard-page library"><h1 class="page-heading">Titles</h1>'+shelf(books)+'</main>')
for b in books:
    render('titles/'+b['slug'],b['title'],b['title']+' by '+b['author']+'. '+b['description']+' '+b['status']+'.',detail(b),b)
for page,desc in {'about':'Meet the Seattle imprint behind bold, unusual fiction.',
    'contact':'Contact Planthopper Press about our books or the press.',
    'privacy':'How Planthopper Press handles release alerts and contact messages.',
    'submissions':'Check whether Planthopper Press is accepting unsolicited submissions.'}.items():
    render(page,nav.get(page,'Privacy'),desc,part(page))
render('404','Page not found','Page not found.', '''<main class="frame standard-page lost" id="main">
<img src="./assets/planthopper-logo.svg" width="180" alt="">
<p class="eyebrow">404</p><h1 class="section-heading">We lost the page.</h1>
<a class="button button-primary" href="./titles/index.html">Browse our titles</a></main>''')
Path('sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+
    ''.join('<url><loc>'+url+'</loc></url>\n' for url in urls)+'</urlset>\n')
if not base:
    print('Preview only. Set source/url.txt before publishing to generate absolute URLs.')
