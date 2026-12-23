import json
import os
from pathlib import Path
from .sources import BOARDS as ORIGINAL_BOARDS

CONFIRMED = [
    ('greenhouse','quintoandar','QuintoAndar'),
    ('greenhouse','gympass','Wellhub'),
    ('greenhouse','stone','Stone'),
    ('greenhouse','clara','Clara'),
    ('greenhouse','ebanx','EBANX'),
    ('greenhouse','b12','B12'),
    ('lever','ciandt','CI&T'),
    ('ashby','amplitude','Amplitude'),
    ('ashby','latamcent','LatamCent'),
    ('ashby','darkroom','Darkroom'),
    ('ashby','amboss','AMBOSS'),
    ('ashby','anyone-ai','Anyone AI'),
    ('ashby','openart','OpenArt AI'),
    ('wwr','remote',''),
    ('jobicy','remote',''),
]
CANDIDATES = [
    ('greenhouse','nubank','Nubank'), ('greenhouse','wppmedia','WPP Media'),
    ('greenhouse','cloudwalk','CloudWalk'), ('greenhouse','brex','Brex'),
    ('greenhouse','deel','Deel'), ('greenhouse','remotecom','Remote'),
    ('greenhouse','gitlab','GitLab'), ('greenhouse','elastic','Elastic'),
    ('greenhouse','canonical','Canonical'), ('greenhouse','grafanalabs','Grafana Labs'),
    ('greenhouse','cloudflare','Cloudflare'), ('greenhouse','datadog','Datadog'),
    ('greenhouse','stripe','Stripe'), ('greenhouse','figma','Figma'),
    ('greenhouse','airbnb','Airbnb'), ('greenhouse','reddit','Reddit'),
    ('greenhouse','twilio','Twilio'), ('greenhouse','dlocal','dLocal'),
    ('greenhouse','thoughtworks','Thoughtworks'), ('greenhouse','ifood','iFood'),
    ('lever','brafton','Brafton'), ('lever','dv01','dv01'),
    ('lever','palantir','Palantir'), ('lever','spotify','Spotify'),
    ('lever','wealthsimple','Wealthsimple'), ('lever','kueski','Kueski'),
    ('ashby','openai','OpenAI'), ('ashby','notion','Notion'),
    ('ashby','linear','Linear'), ('ashby','vercel','Vercel'),
    ('ashby','supabase','Supabase'), ('ashby','posthog','PostHog'),
    ('ashby','ramp','Ramp'), ('ashby','anthropic','Anthropic'),
    ('ashby','zapier','Zapier'), ('ashby','webflow','Webflow'),
    ('ashby','elevenlabs','ElevenLabs'), ('ashby','remote','Remote'),
]

def boards():
    rows = [*ORIGINAL_BOARDS, *CONFIRMED]
    if os.getenv('JOBRADAR_INCLUDE_CANDIDATES') == '1':
        rows += CANDIDATES
    path = os.getenv('JOBRADAR_BOARDS_FILE')
    if path:
        extra = json.loads(Path(path).read_text(encoding='utf-8'))
        if not isinstance(extra,list) or any(not isinstance(r,list) or len(r)!=3 or not all(isinstance(v,str) for v in r) for r in extra):
            raise ValueError('Catálogo extra inválido')
        rows += [tuple(r) for r in extra]
    if os.getenv('JOOBLE_API_KEY'):
        rows.append(('jooble','br',''))
    return list({(s,b):(s,b,c) for s,b,c in rows}.values())
