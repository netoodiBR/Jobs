import httpx
from app.sources import build
from app.sources_extra import fetch, relevant
from app.classify import areas, regions, skills
from app.discovery import diverse, statistics
from app.source_catalog import boards


def test_ashby():
    payload={'jobs':[{'title':'UX Designer','location':'Brazil','secondaryLocations':[{'location':'Recife, PE'}],'workplaceType':'Remote','descriptionPlain':'Figma','jobUrl':'https://jobs.ashbyhq.com/acme/abc','isListed':True},{'title':'Hidden','isListed':False}]}
    with httpx.Client(transport=httpx.MockTransport(lambda r:httpx.Response(200,json=payload))) as client:
        jobs=fetch(client,'ashby','acme','ACME')
    assert len(jobs)==1 and relevant(jobs[0])
    assert jobs[0].regions==['PE'] and jobs[0].skills==['Figma']


def test_wwr():
    xml='<rss><channel><item><title>ACME: UX Designer</title><link>https://weworkremotely.com/remote-jobs/acme</link><guid>abc</guid><region>Brazil</region><description>Figma</description><category>Design</category></item></channel></rss>'
    with httpx.Client(transport=httpx.MockTransport(lambda r:httpx.Response(200,text=xml))) as client:
        jobs=fetch(client,'wwr','remote','')
    assert jobs[0].company=='ACME' and jobs[0].remote_scope=='brazil_possible'


def test_jobicy_cursor():
    def mock(r):
        cursor=r.url.params.get('cursor')
        return httpx.Response(200,json={'jobs':[{'id':2 if cursor else 1,'jobTitle':'Marketing Manager','companyName':'ACME','jobGeo':'Anywhere','jobDescription':'SEO','jobIndustry':['Marketing'],'url':'https://jobicy.com/jobs/'+('2' if cursor else '1')}],'nextCursor':None if cursor else 'next'})
    with httpx.Client(transport=httpx.MockTransport(mock)) as client:
        jobs=fetch(client,'jobicy','remote','')
    assert len(jobs)==2 and all(relevant(j) for j in jobs)


def test_jooble(monkeypatch):
    import app.sources_extra as extra
    monkeypatch.setenv('JOOBLE_API_KEY','fake')
    monkeypatch.setattr(extra,'JOOBLE_QUERIES',('designer',))
    def mock(r):
        assert r.url.host=='br.jooble.org'
        return httpx.Response(200,json={'totalCount':1,'jobs':[{'id':1,'title':'Designer','company':'ACME','location':'Recife, PE','snippet':'Figma','link':'https://br.jooble.org/jdp/1'}]})
    with httpx.Client(transport=httpx.MockTransport(mock)) as client:
        jobs=fetch(client,'jooble','br','')
    assert len(jobs)==1 and relevant(jobs[0])


def test_diversity():
    def job(i,company):
        return build('demo','test',i,company,'Dev Python','Python','Recife, PE','https://example.com')
    jobs=[job(str(i),'A') for i in range(5)]+[job('B','B'),job('C','C')]
    result=diverse(jobs)
    assert len(result)==len(jobs) and len({j.company for j in result[:3]})==3
    assert statistics(jobs)['companies']==3


def test_classification():
    assert 'tech' in areas('Programador')
    assert 'marketing' in areas('Gestora de tráfego')
    assert 'design' in areas('Diretora de Arte')
    assert 'AM' in regions('Manaus, AM')
    assert len(__import__('app.classify',fromlist=['REGIONS']).REGIONS)==27
    assert 'Spring Boot' in skills('Java Spring Boot')


def test_catalog(monkeypatch):
    monkeypatch.delenv('JOBRADAR_INCLUDE_CANDIDATES',raising=False)
    monkeypatch.delenv('JOBRADAR_BOARDS_FILE',raising=False)
    monkeypatch.delenv('JOOBLE_API_KEY',raising=False)
    default=boards()
    assert len(default)==20
    assert ('lever','bluelightconsulting','Bluelight Consulting') in default
    monkeypatch.setenv('JOBRADAR_INCLUDE_CANDIDATES','1')
    assert len(boards())==58
