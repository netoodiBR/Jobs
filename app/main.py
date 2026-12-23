import os
from contextlib import asynccontextmanager
from typing import Literal
from fastapi import FastAPI, File, UploadFile, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from . import db
from .classification import enable
from .classify import norm, skills
from .match import extract, rank, MAX_BYTES
from .models import Job
from .discovery import diverse, statistics, timestamp

enable()

@asynccontextmanager
async def lifespan(app):
    db.init(); yield

app=FastAPI(title='JobRadar API',version='0.2.0',lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=os.getenv('CORS_ORIGINS','http://localhost:5173,http://127.0.0.1:5173').split(','),allow_methods=['GET','POST'],allow_headers=['Content-Type'])
Area=Literal['tech','marketing','design']; Mode=Literal['remote','hybrid','onsite','unknown']
Order=Literal['diverse','recent','collected']

def filtered(q='',area=None,region=None,modality=None,brazil_remote=False):
    jobs=db.all_jobs(); words=norm(q).split()
    return [j for j in jobs if (not words or all(w in norm(' '.join([j.title,j.company,j.description,j.location])) for w in words)) and (not area or area in j.areas) and (not region or region.upper() in j.regions) and (not modality or modality==j.modality) and (not brazil_remote or (j.modality=='remote' and j.remote_scope in ('brazil_possible','worldwide')))]

@app.get('/health')
def health(): return {'status':'ok'}

@app.get('/sources')
def sources(): return db.status()

@app.get('/stats')
def stats(): return statistics([j for j in db.all_jobs() if not j.demo])

@app.get('/jobs')
def jobs(q:str=Query('',max_length=200),area:Area|None=None,region:str|None=Query(None,max_length=2),modality:Mode|None=None,brazil_remote:bool=False,limit:int=Query(30,ge=1,le=100),offset:int=Query(0,ge=0),order:Order='diverse'):
    result=filtered(q,area,region,modality,brazil_remote)
    if order=='diverse': result=diverse(result)
    elif order=='recent': result=sorted(result,key=lambda j:(-timestamp(j),j.id))
    return {'total':len(result),'items':result[offset:offset+limit]}

@app.get('/jobs/{job_id}',response_model=Job)
def job_detail(job_id:str):
    for j in db.all_jobs():
        if j.id==job_id: return j
    raise HTTPException(404,'Vaga não encontrada ou inativa')

@app.post('/match')
def match(file:UploadFile=File(...),q:str=Query('',max_length=200),area:Area|None=None,region:str|None=Query(None,max_length=2),modality:Mode|None=None,brazil_remote:bool=False,limit:int=Query(30,ge=1,le=100),offset:int=Query(0,ge=0)):
    try:
        text=extract(file.filename or '',file.file.read(MAX_BYTES+1))
    except ValueError as exc: raise HTTPException(422,str(exc)) from exc
    finally: file.file.close()
    cv=skills(text)
    results=[rank(j,cv) for j in filtered(q,area,region,modality,brazil_remote)]
    results.sort(key=lambda m:(m.score if m.score is not None else -1,len(m.matched_skills)),reverse=True)
    return {'cv_skills':cv,'total':len(results),'items':results[offset:offset+limit],'method':'Percentual de habilidades mencionadas na vaga que foram detectadas no currículo. Não avalia experiência, senioridade ou chance de contratação.'}
