import httpx
import pytest
from fastapi.testclient import TestClient
from app import db
from app.classify import regions, skills, scope, modality
from app.main import app
from app.match import rank, extract
from app.sources import build, fetch, relevant

@pytest.fixture
def job(tmp_path,monkeypatch):
    monkeypatch.setenv('JOBRADAR_DB',str(tmp_path/'test.sqlite3')); db.init()
    j=build('demo','test','1','Teste','Dev Python','Python SQL Docker','Recife, PE','https://example.com',category='software',declared='remote')
    db.save_snapshot(j.source_key,[j]); return j

def test_classification():
    assert regions('Recife, Pernambuco / Florianópolis, SC')==['PE','SC']
    assert regions('Europe')==[]
    assert skills('Python, JS, C++, AWS, React.js')==['AWS','C++','JavaScript','Python','React']
    assert 'Java' not in skills('JavaScript')
    assert modality('Designer','São Paulo')=='unknown'
    assert scope('Worldwide','remote')=='worldwide'
    assert scope('United States','remote')=='other_region'

def test_snapshot(job):
    db.save_snapshot(job.source_key,[job]); assert len(db.all_jobs())==1
    db.record_failure(job.source_key); assert len(db.all_jobs())==1
    db.save_snapshot(job.source_key,[]); assert db.all_jobs()==[]

def test_match(job):
    result=rank(job,['Python','SQL']); assert result.score==67
    assert result.skills_not_found==['Docker']
    assert rank(job.model_copy(update={'skills':[]}),[]).score is None

def test_api(job):
    with TestClient(app) as client:
        assert client.get('/health').json()=={'status':'ok'}
        assert client.get('/jobs?region=PE&area=tech&brazil_remote=true').json()['total']==1
        assert client.get('/jobs?region=SC').json()['total']==0
        assert client.get('/jobs/'+job.id).status_code==200
        assert client.get('/jobs/missing').status_code==404
        r=client.post('/match',files={'file':('cv.txt',b'Conhecimento em Python e SQL','text/plain')})
        assert r.status_code==200 and r.json()['items'][0]['score']==67
        assert client.post('/match',files={'file':('cv.exe',b'bad')}).status_code==422

def test_greenhouse_adapter():
    def mock(request):
        assert request.url.params['content']=='true'
        return httpx.Response(200,json={'jobs':[{'id':1,'title':'UX Designer','content':'&lt;p&gt;Figma&lt;/p&gt;','location':{'name':'Florianópolis, SC'},'absolute_url':'https://example.com','departments':[]}]})
    with httpx.Client(transport=httpx.MockTransport(mock)) as client:
        j=fetch(client,'greenhouse','test','Test')[0]
    assert j.description=='Figma' and j.areas==['design'] and relevant(j)

def test_lever_adapter():
    payload=[{'id':'a','text':'Backend Developer','hostedUrl':'https://example.com','categories':{'allLocations':['Recife, Brazil','São Paulo, Brazil'],'team':'Engineering'},'workplaceType':'remote','descriptionPlain':'Python','lists':[{'text':'Requirements','content':'<li>Docker</li>'}]}]
    with httpx.Client(transport=httpx.MockTransport(lambda r:httpx.Response(200,json=payload))) as client:
        j=fetch(client,'lever','test','Test')[0]
    assert j.regions==['PE','SP'] and j.skills==['Docker','Python'] and relevant(j)

def test_remotive_adapter():
    payload={'jobs':[{'id':1,'title':'Marketing Manager','company_name':'Test','url':'https://remotive.com/example','category':'Marketing','candidate_required_location':'USA','description':'SEO'}]}
    with httpx.Client(transport=httpx.MockTransport(lambda r:httpx.Response(200,json=payload))) as client:
        j=fetch(client,'remotive','remote','')[0]
    assert j.modality=='remote' and j.remote_scope=='other_region' and not relevant(j)

def test_cv():
    assert extract('cv.txt',b'Python and SQL')=='Python and SQL'
    with pytest.raises(ValueError): extract('cv.pdf',b'invalid')
    with pytest.raises(ValueError): extract('cv.txt',b'')
