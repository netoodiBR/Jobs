import logging
from datetime import datetime, timezone, timedelta
import httpx
from . import db
from .sources import BOARDS, fetch, relevant

logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(message)s')
log=logging.getLogger(__name__)

def run():
    db.init(); failures=0
    with httpx.Client(timeout=30,follow_redirects=True,headers={'User-Agent':'JobRadar-learning-project/0.1'}) as client:
        for source,board,company in BOARDS:
            key=f'{source}:{board}'
            previous=db.last_attempt(key)
            if source=='remotive' and previous and datetime.now(timezone.utc)-datetime.fromisoformat(previous)<timedelta(hours=6):
                log.info('%s: intervalo mínimo de 6h',key); continue
            # Registra tentativa antes da rede; conserva snapshot anterior em falhas.
            db.record_failure(key,'running')
            try:
                raw=fetch(client,source,board,company)
                if not raw: raise ValueError('Resposta vazia: preservando snapshot anterior por segurança')
                jobs=[j for j in raw if relevant(j)]
                db.save_snapshot(key,jobs)
                log.info('%s: %d de %d vagas',key,len(jobs),len(raw))
            except (httpx.HTTPError,ValueError,KeyError,TypeError,AttributeError,IndexError) as exc:
                db.record_failure(key); failures+=1; log.warning('%s falhou (%s)',key,type(exc).__name__)
    return failures

if __name__=='__main__': raise SystemExit(1 if run() else 0)
