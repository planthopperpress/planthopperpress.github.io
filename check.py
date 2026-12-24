"""Check generated pages and links without submitting any forms."""
from pathlib import Path
from urllib.parse import urlsplit
import json, re, os
from xml.etree import ElementTree

os.chdir(Path(__file__).resolve().parent)
base=Path('source/url.txt').read_text().strip()
assert base == 'https://'+Path('CNAME').read_text().strip()
urls=[n.text for n in ElementTree.parse('sitemap.xml').findall('.//{*}loc')]
assert len(set(urls))==len(urls)==6+len(json.loads(Path('source/books.json').read_text()))
def local(path):
    return Path(path)/'index.html' if path.endswith('/') or not path else Path(path)
for url in urls+[base+'/404.html']:
    assert url.startswith(base+'/')
    page=local(url[len(base)+1:])
    html=page.read_text()
    assert html.count('<h1 ')+html.count('<h1>')==1,page
    for link in re.findall(r'(?:href|src)="([^"]+)"',html):
        u=urlsplit(link)
        if u.netloc and u.netloc!=urlsplit(base).netloc:
            continue
        dest=local(u.path.lstrip('/')) if u.netloc else page.parent/u.path if u.path else page
        assert dest.is_file(),(page,link)
        if u.fragment:
            assert 'id="'+u.fragment+'"' in dest.read_text(),(page,link)
    if page.name=='404.html':
        continue
    assert f'rel="canonical" href="{url}"' in html
    data=json.loads(re.search('<script type="application/ld\\+json">(.*?)</script>',html)[1])
    assert data['@type'] in ['Book','Organization']
    image=re.search('property="og:image" content="(.*?)"',html)[1]
    assert image.startswith(base+'/') and Path(image[len(base)+1:]).is_file()
print('Checked',len(urls),'sitemap entries, structured data, social images, internal links and 404 page.')
