from . import classify

EXTRA_AREAS = {
    'tech': ('programador','programadora','programmer','engenheiro de software','engenheira de software','desenvolvimento de sistemas','cientista de dados','data scientist','analista de bi','business intelligence','analista de infraestrutura','suporte tecnico','help desk','sistemas de informacao','arquiteto de solucoes','solutions architect','mobile','android','ios','engenharia de dados','ciencia de dados','ciberseguranca','cybersecurity','analista de testes','quality assurance','estagio em ti','computer science','software development','analytics engineer','analista de dados','analista de tecnologia'),
    'marketing': ('analista de midia','gestor de trafego','gestora de trafego','midia paga','midia programatica','e-commerce','ecommerce','community manager','performance media','demand generation','acquisition','publicitario','publicitaria','publicidade e propaganda','relacoes publicas','digital marketing','marketing digital','influencer','assessor de imprensa','assessoria de imprensa'),
    'design': ('diretor de arte','diretora de arte','editor de video','editora de video','ilustradora','motion graphics','graphic design','design grafico','designer grafico','product designer','visual designer','web designer','ux researcher','user experience','user interface','design de produto','criacao','audiovisual','ux writing','ux writer'),
}
EXTRA_REGIONS = {
    'AC': ('acre','rio branco','ac'), 'AL': ('alagoas','maceio','al'),
    'AP': ('amapa','macapa','ap'), 'AM': ('amazonas','manaus','am'),
    'MA': ('maranhao','sao luis','ma'), 'MT': ('mato grosso','cuiaba','mt'),
    'MS': ('mato grosso do sul','campo grande','ms'), 'PA': ('para','belem','pa'),
    'PI': ('piaui','teresina','pi'), 'RN': ('rio grande do norte','natal','rn'),
    'RO': ('rondonia','porto velho','ro'), 'RR': ('roraima','boa vista','rr'),
    'SE': ('sergipe','aracaju','se'), 'TO': ('tocantins','palmas','to'),
}
EXTRA_SKILLS = {
    'Spring Boot': ('spring boot','springboot'), '.NET': ('.net','dotnet'),
    'Next.js': ('next.js','nextjs'), 'NestJS': ('nestjs','nest.js'),
    'Flutter': ('flutter',), 'Kotlin': ('kotlin',), 'Swift': ('swift',),
    'React Native': ('react native',), 'GraphQL': ('graphql',),
    'Playwright': ('playwright',), 'Cypress': ('cypress',), 'Pytest': ('pytest',),
    'Looker Studio': ('looker studio','google data studio'), 'TikTok Ads': ('tiktok ads',),
    'Google Tag Manager': ('google tag manager','gtm'), 'Canva': ('canva',),
    'Adobe Premiere': ('adobe premiere','premiere pro'), 'Framer': ('framer',),
    'Webflow': ('webflow',), 'Blender': ('blender',), 'Miro': ('miro',),
}

def enable():
    for name,aliases in EXTRA_AREAS.items():
        classify.AREAS[name] = tuple(dict.fromkeys((*classify.AREAS[name],*aliases)))
    for name,aliases in EXTRA_REGIONS.items():
        if name == 'PA': aliases = ('belem','pa','estado do para')
        classify.REGIONS.setdefault(name,aliases)
    classify.SKILLS.update(EXTRA_SKILLS)
