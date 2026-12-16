from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, BadZipFile
from pypdf import PdfReader
from docx import Document
from .classify import skills
from .models import Job, Match

MAX_BYTES=5*1024*1024

def extract(filename, data):
    if not data or len(data)>MAX_BYTES: raise ValueError('Arquivo vazio ou maior que 5 MB')
    ext=Path(filename).suffix.lower()
    try:
        if ext=='.pdf':
            pdf=PdfReader(BytesIO(data))
            if pdf.is_encrypted or len(pdf.pages)>30: raise ValueError('PDF protegido ou maior que 30 páginas')
            text='\n'.join(p.extract_text() or '' for p in pdf.pages)
        elif ext=='.docx':
            with ZipFile(BytesIO(data)) as archive:
                if sum(i.file_size for i in archive.infolist())>25*1024*1024: raise ValueError('DOCX expandido muito grande')
            doc=Document(BytesIO(data)); text='\n'.join([p.text for p in doc.paragraphs]+[c.text for t in doc.tables for r in t.rows for c in r.cells])
        elif ext=='.txt': text=data.decode('utf-8-sig')
        else: raise ValueError('Use PDF, DOCX ou TXT')
    except ValueError: raise
    except Exception as exc: raise ValueError('Não foi possível ler o arquivo') from exc
    if len(text.strip())<10: raise ValueError('Sem texto suficiente; PDF digitalizado precisa de OCR externo')
    if len(text)>200000: raise ValueError('Currículo com texto muito longo')
    return text

def rank(job: Job, cv_skills):
    needed=set(job.skills); found=needed & set(cv_skills)
    return Match(job=job,score=round(100*len(found)/len(needed)) if needed else None,matched_skills=sorted(found),skills_not_found=sorted(needed-found))
