from . import db
from .sources import build

if __name__=='__main__':
    db.init()
    rows=[('1','Dev Python Júnior','Python, SQL, FastAPI, Git','Recife, Pernambuco','hybrid'),('2','UX Designer','Figma, UX research, design system','Florianópolis, Santa Catarina','onsite'),('3','Analista de Marketing','SEO, Google Ads, GA4','São Paulo, SP','hybrid'),('4','Backend Developer','Python, Docker, AWS, PostgreSQL','Brazil','remote')]
    jobs=[build('demo','local',i,'Empresa fictícia',title,desc,loc,'https://example.com',declared=mode).model_copy(update={'demo':True}) for i,title,desc,loc,mode in rows]
    db.save_snapshot('demo:local',jobs)
    print('4 vagas fictícias. Use um banco separado para dados reais.')
