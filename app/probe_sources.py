import httpx
from .source_catalog import boards
from .sources_extra import fetch,relevant

def run():
    with httpx.Client(timeout=30,follow_redirects=True,headers={'User-Agent':'JobRadar-learning-project/0.2'}) as client:
        for source,board,company in boards():
            if source not in ('greenhouse','lever','ashby'): continue
            try:
                jobs=fetch(client,source,board,company)
                print(f'{source}:{board} | recebidas={len(jobs)} | relevantes={sum(relevant(j) for j in jobs)}')
            except Exception as exc:
                print(f'{source}:{board} | FALHA {type(exc).__name__}')

if __name__=='__main__': run()
