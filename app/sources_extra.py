import os
from urllib.parse import quote, urlsplit
from email.utils import parsedate_to_datetime
import xml.etree.ElementTree as ET
from .sources import fetch as fetch_original, build, relevant
from .classification import enable

enable()

JOOBLE_QUERIES = (
    'desenvolvedor', 'programador', 'analista de dados', 'engenheiro de software',
    'suporte técnico', 'devops', 'segurança da informação', 'marketing digital',
    'social media', 'gestor de tráfego', 'SEO', 'copywriter', 'designer',
    'UX UI', 'diretor de arte', 'estágio tecnologia', 'estágio marketing', 'estágio design',
)

def unique(jobs):
    return list({j.id:j for j in jobs}.values())

def rows(payload, key):
    data = payload[key]
    if not isinstance(data,list):
        raise ValueError('Resposta inesperada')
    return data

def address(obj):
    if not isinstance(obj,dict): return ''
    obj = obj.get('postalAddress',obj) or {}
    return ', '.join(str(obj.get(k) or '') for k in ('addressLocality','addressRegion','addressCountry') if obj.get(k))

def fetch_ashby(client, board, company):
    r = client.get(f'https://api.ashbyhq.com/posting-api/job-board/{quote(board,safe="")}')
    r.raise_for_status()
    result = []
    for j in rows(r.json(),'jobs'):
        if j.get('isListed') is False: continue
        loc = [j.get('location') or '', address(j.get('address'))]
        for item in j.get('secondaryLocations') or []:
            loc.extend([item.get('location') or '',address(item.get('address'))])
        loc = ' / '.join(dict.fromkeys(x for x in loc if x))
        url = j.get('jobUrl') or j.get('applyUrl')
        external_id = j.get('id') or (urlsplit(url).path.rstrip('/').split('/')[-1] if url else '')
        result.append(build('ashby',board,external_id,company,j['title'],
            j.get('descriptionPlain') or j.get('descriptionHtml') or '',loc,url,
            ' '.join([j.get('department') or '',j.get('team') or '']),
            j.get('workplaceType') or '', published=j.get('publishedAt')))
    return unique(result)

def field(item,name):
    for node in item:
        if node.tag.rsplit('}',1)[-1] == name:
            return (node.text or '').strip()
    return ''

def fetch_wwr(client, board):
    r = client.get('https://weworkremotely.com/remote-jobs.rss')
    r.raise_for_status()
    root = ET.fromstring(r.content)
    channel = root.find('channel')
    if channel is None: raise ValueError('RSS inválido')
    result=[]
    for item in channel.findall('item'):
        title=field(item,'title')
        company, sep, role=title.partition(': ')
        if not sep: company,role='Empresa não informada',title
        company=field(item,'company') or company
        url=field(item,'link')
        date=field(item,'pubDate')
        try: published=parsedate_to_datetime(date).isoformat() if date else None
        except (ValueError,TypeError,OverflowError): published=None
        result.append(build('wwr',board,field(item,'guid') or url,company,role,
            field(item,'description'),field(item,'region') or field(item,'location'),url,
            field(item,'category'),'remote',published=published))
    return unique(result)

def fetch_jooble(client, board):
    key=os.environ['JOOBLE_API_KEY']
    max_pages=max(1,min(10,int(os.getenv('JOOBLE_PAGES','2'))))
    result=[]
    url=f'https://br.jooble.org/api/{quote(key,safe="")}'
    for query in JOOBLE_QUERIES:
        for page in range(1,max_pages+1):
            r=client.post(url,json={'keywords':query,'location':'Brasil','page':page,'ResultOnPage':50})
            r.raise_for_status()
            data=r.json(); items=rows(data,'jobs')
            for j in items:
                result.append(build('jooble',board,j['id'],j.get('company') or 'Empresa não informada',
                    j['title'],j.get('snippet') or '',j.get('location') or '',j['link'],
                    updated=j.get('updated'),salary=j.get('salary') or None))
            if not items or page*50 >= data.get('totalCount',page*50): break
    return unique(result)

def fetch_jobicy(client, board):
    params={'count':100}; seen=set(); result=[]
    for _ in range(100):
        r=client.get('https://jobicy.com/api/jobs',params=params)
        r.raise_for_status(); data=r.json()
        if data.get('success') is False: raise ValueError('Resposta Jobicy inválida')
        for j in rows(data,'jobs'):
            result.append(build('jobicy',board,j['id'],j['companyName'],j['jobTitle'],
                j.get('jobDescription') or j.get('jobExcerpt') or '',j.get('jobGeo') or '',j['url'],
                ' '.join(j.get('jobIndustry') or []),'remote',published=j.get('pubDate')))
        cursor=data.get('nextCursor')
        if not cursor: return unique(result)
        if cursor in seen: raise ValueError('Cursor repetido')
        seen.add(cursor); params['cursor']=cursor
    raise ValueError('Limite de paginação Jobicy')

def fetch(client, source, board, company):
    if source=='ashby': return fetch_ashby(client,board,company)
    if source=='wwr': return fetch_wwr(client,board)
    if source=='jobicy': return fetch_jobicy(client,board)
    if source=='jooble': return fetch_jooble(client,board)
    return fetch_original(client,source,board,company)
