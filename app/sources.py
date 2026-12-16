from datetime import datetime, timezone
from urllib.parse import urlsplit
import hashlib
import httpx
from .models import Job
from .classify import areas, regions, modality, scope, skills, plain

BOARDS = [('greenhouse','vtex','VTEX'), ('greenhouse','rdstation','RD Station'),
          ('lever','oowlish','Oowlish'), ('lever','bluelightconsulting','Bluelight Consulting'),
          ('remotive','remote','')]

def build(source, board, external_id, company, title, description, location, url, category='', declared='', published=None, updated=None, salary=None):
    if not title or not external_id or not url or urlsplit(url).scheme != 'https' or not urlsplit(url).netloc:
        raise ValueError('Registro sem título, ID ou URL HTTPS válida')
    mode = modality(title,location,declared)
    text = plain(description)
    key = f'{source}:{board}'
    return Job(id=hashlib.sha256(f'{key}:{external_id}'.encode()).hexdigest()[:24],source=source,source_key=key,company=company,title=title,description=text,location=location,regions=regions(location),areas=areas(title,category),skills=skills(title+' '+text),modality=mode,remote_scope=scope(location,mode),url=url,published_at=published,updated_at=updated,salary=salary)

def fetch(client: httpx.Client, source, board, company):
    if source == 'greenhouse':
        r = client.get(f'https://boards-api.greenhouse.io/v1/boards/{board}/jobs', params={'content':'true'}); r.raise_for_status()
        raw = r.json()['jobs']
        if not isinstance(raw,list): raise ValueError('Resposta inesperada')
        return [build(source,board,j['id'],company,j['title'],j.get('content') or '',(j.get('location') or {}).get('name') or '',j['absolute_url'],' '.join(x.get('name','') for x in j.get('departments',[])),updated=j.get('updated_at')) for j in raw]
    if source == 'lever':
        # Lever oferece paginação skip/limit; só desativa após a coleta completa.
        raw = []; skip=0; limit=100
        while True:
            r=client.get(f'https://api.lever.co/v0/postings/{board}',params={'mode':'json','skip':skip,'limit':limit}); r.raise_for_status(); page=r.json()
            if not isinstance(page,list): raise ValueError('Resposta inesperada')
            raw.extend(page)
            if len(page)<limit: break
            skip+=limit
            if skip>10000: raise ValueError('Limite de segurança na paginação')
        out=[]
        for j in raw:
            cat=j.get('categories') or {}; loc=' / '.join(cat.get('allLocations') or [cat.get('location') or ''])
            descriptions = [j.get('descriptionPlain') or j.get('description') or '', *(x.get('text','')+' '+x.get('content','') for x in j.get('lists',[])),j.get('additionalPlain') or j.get('additional') or '']
            date=datetime.fromtimestamp(j['createdAt']/1000,timezone.utc).isoformat() if j.get('createdAt') else None
            out.append(build(source,board,j['id'],company,j['text'],' '.join(descriptions),loc,j['hostedUrl'],(cat.get('team') or '')+' '+(cat.get('department') or ''),j.get('workplaceType') or '',published=date))
        return out
    if source == 'remotive':
        r=client.get('https://remotive.com/api/remote-jobs'); r.raise_for_status(); raw=r.json()['jobs']
        if not isinstance(raw,list): raise ValueError('Resposta inesperada')
        return [build(source,board,j['id'],j['company_name'],j['title'],j.get('description') or '',j.get('candidate_required_location') or '',j['url'],j.get('category') or '', 'remote',j.get('publication_date'),salary=j.get('salary') or None) for j in raw]
    raise ValueError('Fonte não implementada')

def relevant(job):
    from .classify import has
    return bool(job.areas and (job.regions or has(job.location,'brazil') or has(job.location,'brasil') or (job.modality=='remote' and job.remote_scope in ('worldwide','brazil_possible','unknown'))))
