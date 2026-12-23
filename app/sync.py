import logging
from datetime import datetime, timezone, timedelta
import xml.etree.ElementTree as ET
import httpx
from . import db
from .source_catalog import boards
from .sources_extra import fetch, relevant

logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(message)s')
log=logging.getLogger(__name__)
logging.getLogger('httpx').setLevel(logging.WARNING)
INTERVALS={'remotive':6,'wwr':2,'jobicy':3,'jooble':24}

def run():
    db.init(); failures=0
    with httpx.Client(timeout=30,follow_redirects=True,headers={'User-Agent':'JobRadar-learning-project/0.2'}) as client:
        for source,board,company in boards():
            key=f'{source}:{board}'
            previous=db.last_attempt(key)
            hours=INTERVALS.get(source,0)
            if hours and previous and datetime.now(timezone.utc)-datetime.fromisoformat(previous)<timedelta(hours=hours):
                log.info('%s: intervalo mínimo de %sh',key,hours); continue
            db.record_failure(key,'running')
            try:
                raw=fetch(client,source,board,company)
                if not raw: raise ValueError('Resposta vazia')
                jobs=[j for j in raw if relevant(j)]
                db.save_snapshot(key,jobs)
                log.info('%s: %d coletadas, %d relevantes, %d descartadas',key,len(raw),len(jobs),len(raw)-len(jobs))
            except (httpx.HTTPError,ValueError,KeyError,TypeError,AttributeError,IndexError,ET.ParseError) as exc:
                db.record_failure(key); failures+=1
                log.warning('%s falhou (%s)',key,type(exc).__name__)
    return failures

if __name__=='__main__': raise SystemExit(1 if run() else 0)
