import re
import unicodedata
from html import unescape
from html.parser import HTMLParser

class TextParser(HTMLParser):
    def __init__(self):
        super().__init__(); self.parts = []; self.hidden = 0
    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style'): self.hidden += 1
    def handle_endtag(self, tag):
        if tag in ('script', 'style'): self.hidden = max(0, self.hidden - 1)
    def handle_data(self, data):
        if not self.hidden: self.parts.append(data)

def plain(value):
    parser = TextParser(); parser.feed(unescape(value or ''))
    return ' '.join(' '.join(parser.parts).split())

def norm(text):
    return ''.join(c for c in unicodedata.normalize('NFKD', text or '') if not unicodedata.combining(c)).lower()

def has(text, phrase):
    return bool(re.search(r'(?<![\w])' + re.escape(norm(phrase)) + r'(?![\w])', norm(text)))

AREAS = {
    'tech': ('software','dev','developer','desenvolvedor','desenvolvedora','engenharia de software','engineer','engenheiro de dados','backend','front-end','frontend','full stack','fullstack','full-stack','devops','cloud','data','dados','qa','security','seguranca da informacao','ti','sre','machine learning','analista de sistemas','product manager','product owner'),
    'marketing': ('marketing','growth','seo','sem','social media','midias sociais','copywriter','redator','redatora','crm','paid media','trafego','performance marketing','comunicacao','conteudo','brand','branding','content','publicidade'),
    'design': ('design','designer','ux','ui','ux/ui','direcao de arte','art director','motion','illustrator','ilustrador','pesquisa de usuario'),
}
REGIONS = {
    'PE': ('pernambuco','recife','olinda','jaboatao','cabo de santo agostinho','caruaru','porto digital','petrolina','pe'),
    'SC': ('santa catarina','florianopolis','joinville','blumenau','sao jose, sc','sc'),
    'SP': ('sao paulo','campinas','sao jose dos campos','santos','barueri','sp'),
    'RJ': ('rio de janeiro','niteroi','rj'),
    'MG': ('minas gerais','belo horizonte','uberlandia','mg'),
    'PR': ('parana','curitiba','londrina','maringa','pr'),
    'RS': ('rio grande do sul','porto alegre','canoas','rs'),
    'CE': ('ceara','fortaleza','ce'), 'BA': ('bahia','salvador','ba'),
    'DF': ('distrito federal','brasilia','df'), 'ES': ('espirito santo','vitoria','es'),
    'GO': ('goias','goiania','go'), 'PB': ('paraiba','joao pessoa','pb'),
}
SKILLS = {
    'Python': ('python',), 'JavaScript': ('javascript','js'), 'TypeScript': ('typescript','ts'),
    'React': ('react','react.js','reactjs'), 'Node.js': ('node.js','nodejs'), 'Java': ('java',),
    'C#': ('c#','c sharp'), 'C++': ('c++',), 'Go': ('golang','go programming','linguagem go'),
    'PHP': ('php',), 'Ruby': ('ruby',), 'SQL': ('sql',), 'PostgreSQL': ('postgresql','postgres'),
    'MySQL': ('mysql',), 'MongoDB': ('mongodb',), 'Redis': ('redis',), 'Git': ('git',),
    'Docker': ('docker',), 'Kubernetes': ('kubernetes','k8s'), 'AWS': ('aws','amazon web services'),
    'S3': ('s3',), 'EC2': ('ec2',), 'IAM': ('iam',), 'Azure': ('azure',), 'GCP': ('gcp','google cloud'),
    'Linux': ('linux',), 'Terraform': ('terraform',), 'CI/CD': ('ci/cd','continuous integration'),
    'FastAPI': ('fastapi',), 'Django': ('django',), 'Flask': ('flask',), 'REST': ('rest','restful'),
    'HTML': ('html','html5'), 'CSS': ('css','css3'), 'Vue': ('vue','vue.js'), 'Angular': ('angular',),
    'Power BI': ('power bi','powerbi'), 'Excel': ('excel',), 'Pandas': ('pandas',), 'Spark': ('apache spark','pyspark'),
    'Machine learning': ('machine learning','aprendizado de maquina'), 'Figma': ('figma',),
    'Adobe Photoshop': ('photoshop',), 'Adobe Illustrator': ('adobe illustrator','illustrator'),
    'After Effects': ('after effects',), 'UX research': ('ux research','pesquisa de usuario','user research'),
    'Design systems': ('design system','design systems','sistema de design'),
    'Prototipagem': ('prototipagem','prototyping'), 'Acessibilidade': ('acessibilidade','accessibility','wcag'),
    'UI design': ('ui design','user interface design','design de interface'),
    'SEO': ('seo','search engine optimization'), 'Google Ads': ('google ads','adwords'),
    'Meta Ads': ('meta ads','facebook ads'), 'GA4': ('ga4','google analytics'),
    'CRM': ('crm',), 'HubSpot': ('hubspot',), 'RD Station': ('rd station',),
    'Copywriting': ('copywriting','copywriter'), 'Email marketing': ('email marketing','e-mail marketing'),
    'Social media': ('social media','midias sociais'), 'Marketing de conteúdo': ('content marketing','marketing de conteudo'),
    'Testes A/B': ('a/b testing','teste a/b','testes a/b'),
}

def skills(text):
    return sorted(name for name, aliases in SKILLS.items() if any(has(text, a) for a in aliases))

def areas(title, category=''):
    return [area for area, words in AREAS.items() if any(has(title+' '+category,w) for w in words)]

def regions(location):
    # Siglas de UF só em segmentos próprios (evita 'go', 'pr' etc. em frases inglesas).
    segments = [norm(s.strip()) for s in re.split(r'[,/;|()–—]', location)]
    return [uf for uf, names in REGIONS.items() if any((norm(n) in segments if len(n)==2 else has(location,n)) for n in names)]

def modality(title, location, declared=''):
    d = norm(declared)
    if d in ('remote','remoto'): return 'remote'
    if d in ('hybrid','hibrido'): return 'hybrid'
    if d in ('on-site','onsite','on site','presencial'): return 'onsite'
    text = title+' '+location
    for mode, words in [('hybrid',('hybrid','hibrido','hibrida')),('remote',('remote','remoto','remota','home office','work from home')),('onsite',('onsite','on-site','presencial'))]:
        if any(has(text,w) for w in words): return mode
    return 'unknown'

def scope(location, mode):
    if mode != 'remote': return 'not_applicable'
    if any(has(location,w) for w in ('worldwide','anywhere','global','mundial')): return 'worldwide'
    if regions(location) or any(has(location,w) for w in ('brazil','brasil','latin america','latam','south america','america latina','america do sul')): return 'brazil_possible'
    if any(has(location,w) for w in ('usa','united states','us only','remote us','canada','europe','emea','uk','united kingdom','india','australia')): return 'other_region'
    return 'unknown'
