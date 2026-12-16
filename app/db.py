import os, sqlite3
from pathlib import Path
from contextlib import contextmanager
from datetime import datetime, timezone
from .models import Job

def now(): return datetime.now(timezone.utc).isoformat()

def db_path(): return os.getenv('JOBRADAR_DB','data/jobs.sqlite3')

@contextmanager
def connection():
    path=db_path(); Path(path).parent.mkdir(parents=True,exist_ok=True)
    con=sqlite3.connect(path,timeout=20)
    try:
        con.execute('PRAGMA journal_mode=WAL')
        with con: yield con
    finally: con.close()

def init():
    with connection() as con:
        con.execute('CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, source_key TEXT NOT NULL, payload TEXT NOT NULL, active INTEGER NOT NULL, last_seen TEXT NOT NULL)')
        con.execute('CREATE INDEX IF NOT EXISTS jobs_source ON jobs(source_key,active)')
        con.execute('CREATE TABLE IF NOT EXISTS sync_log (source_key TEXT PRIMARY KEY, attempted_at TEXT NOT NULL, success_at TEXT, status TEXT NOT NULL, count INTEGER NOT NULL)')

def record_failure(key, status='error'):
    with connection() as con:
        con.execute('INSERT INTO sync_log VALUES (?, ?, NULL, ?, 0) ON CONFLICT(source_key) DO UPDATE SET attempted_at=excluded.attempted_at,status=excluded.status',(key,now(),status))

def last_attempt(key):
    with connection() as con:
        row=con.execute('SELECT attempted_at FROM sync_log WHERE source_key=?',(key,)).fetchone()
    return row[0] if row else None

def save_snapshot(key, jobs):
    stamp=now()
    if any(j.source_key!=key for j in jobs): raise ValueError('Fonte inconsistente')
    with connection() as con:
        con.execute('UPDATE jobs SET active=0 WHERE source_key=?',(key,))
        for job in jobs:
            job=job.model_copy(update={'last_seen':stamp})
            con.execute('INSERT INTO jobs VALUES (?,?,?,1,?) ON CONFLICT(id) DO UPDATE SET payload=excluded.payload,active=1,last_seen=excluded.last_seen',(job.id,key,job.model_dump_json(),stamp))
        con.execute('INSERT INTO sync_log VALUES (?,?,?,?,?) ON CONFLICT(source_key) DO UPDATE SET attempted_at=excluded.attempted_at,success_at=excluded.success_at,status=excluded.status,count=excluded.count',(key,stamp,stamp,'ok',len(jobs)))

def all_jobs():
    with connection() as con:
        return [Job.model_validate_json(row[0]) for row in con.execute('SELECT payload FROM jobs WHERE active=1 ORDER BY last_seen DESC,id')]

def status():
    with connection() as con:
        rows=con.execute('SELECT source_key,attempted_at,success_at,status,count FROM sync_log ORDER BY source_key').fetchall()
    return [dict(zip(('source_key','attempted_at','success_at','status','count'),row)) for row in rows]
