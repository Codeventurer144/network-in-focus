"""Build anonymous dashboard cells from private exports and location research."""
import json, re, unicodedata
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / '.private'
norm = lambda s: re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', s or '').strip())
key = lambda s: norm(s).casefold()
def slug(url):
    return url.split('/in/')[-1].strip('/').lower() if '/in/' in (url or '') else ''

SENIORITIES = ['Owner','Partner','CxO','VP','Director','Manager','Senior','Entry-level','Training','Unpaid','Unknown']
def seniority(title):
    t = key(title)
    if not t: return 'Unknown'
    # Exclude "founder's office", "assistant to CEO", and historical-role claims.
    t = re.split(r'\b(?:ex[- ]|former\b|previously\b)', t)[0]
    if re.search(r"\b(?:assistant|advisor|adviser) to\b|founder['’]s office|office of the", t):
        return 'Entry-level' if 'assistant' in t else 'Unknown'
    if re.search(r'\b(co[- ]?founder|founder|co[- ]?owner|owner|proprietor)\b',t): return 'Owner'
    if re.search(r'\b(?:managing|general|founding|equity|senior) partner\b|^partner$',t): return 'Partner'
    if re.search(r'\b(c[efotiampx]o|ceo|coo|cfo|cto|cio|cmo|cpo|chro|chief .*officer|chief executive|president|managing director)\b',t): return 'CxO'
    if re.search(r'\b(vice[- ]president|vp|svp|evp|avp)\b',t): return 'VP'
    if re.search(r'\b(director|head of|department head|general manager)\b',t): return 'Director'
    if re.search(r'\b(manager|team lead|team leader|supervisor)\b',t): return 'Manager'
    if re.search(r'\b(intern|trainee|student|apprentice|graduate trainee|corper|nysc)\b',t): return 'Training'
    if re.search(r'\b(volunteer|unpaid)\b',t): return 'Unpaid'
    if re.search(r'\b(senior|sr\.?|principal|lead|staff engineer|physician|doctor|professor|lecturer|surgeon|architect)\b',t): return 'Senior'
    if re.search(r'\b(analyst|associate|assistant|junior|officer|developer|engineer|specialist|consultant|accountant|designer|executive|coordinator|administrator|teacher|nurse|technician|operator|representative|scientist|writer|researcher|recruiter)\b',t): return 'Entry-level'
    return 'Unknown'

FUNCTIONS = [
 ('Data & Analytics',r'\b(data|analytics|business intelligence|power bi|machine learning|statistic|bi analyst)\b'),
 ('Finance',r'financ|accountant|accounting|audit|investment|treasury|cfo|credit|banker|valuation'),
 ('People & Talent',r'\bhr\b|human resource|recruit|talent|people operations|people partner|chro'),
 ('Technology',r'software|developer|\bcto\b|\bcio\b|information technology|\bit\b|cyber|web|cloud|full.stack|devops|computer|ai engineer'),
 ('Engineering',r'engineer|technical|process|manufactur|maintenance|construction'),
 ('Sales & Growth',r'sales|business development|growth|commercial|revenue|account manager|customer success'),
 ('Marketing & Creative',r'market|brand|design|creative|content|communications|media|event|producer|copywriter'),
 ('Operations',r'operations|\bcoo\b|procure|supply chain|logistics|project|program|programme|administrat'),
 ('Education & Research',r'student|university|lecturer|professor|educat|teacher|research|academic'),
 ('Health & Legal',r'doctor|physician|nurse|health|medical|lawyer|legal|counsel|solicitor'),
 ('Business Leadership',r'founder|owner|\bceo\b|chief executive|president|managing director|partner|entrepreneur'),
]
def function(title):
    if not title.strip(): return 'Unknown'
    for label, pattern in FUNCTIONS:
        if re.search(pattern,key(title)): return label
    return 'Other Functions'

countries = [f['properties']['name'] for f in json.load(open(ROOT/'data/world.geojson'))['features']]
aliases = {'US':'United States of America','USA':'United States of America','United States':'United States of America',
 'UK':'United Kingdom','UAE':'United Arab Emirates','Hong Kong':'Hong Kong','Singapore':'Singapore',
 'Türkiye':'Turkey','Czechia':'Czech Republic','Bosnia and Herzegovina':'Bosnia and Herzegovina'}
def country_of(text):
    t=norm(text)
    # Do not resolve genuinely ambiguous regional or multi-country markets.
    if t in ['US / UK','US / Serbia','India/Ireland profile','Asia-Pacific','North America','UK/global']: return None
    t=t.split('(')[0].strip()
    for a,b in sorted(aliases.items(),key=lambda z:-len(z[0])):
        if re.search(r'(?<!\w)'+re.escape(a)+r'(?!\w)',t,re.I): return b
    for c in sorted(countries,key=len,reverse=True):
        if re.search(r'(?<!\w)'+re.escape(c)+r'(?!\w)',t,re.I): return c
    if re.search(r'California|Florida|Arizona|Mississippi|Pittsburgh',t,re.I): return 'United States of America'
    if re.search(r'Ontario|Quebec|Nova Scotia',t,re.I): return 'Canada'
    return None

research={}; company_evidence=defaultdict(set); audit=[]
for filename in ['Prospect_Research_Week1.json','Prospect_Research_Weeks_2_and_3.json']:
    path=PRIVATE/filename
    if not path.exists(): continue
    for r in json.load(open(path)):
        loc=r.get('location',r.get('market',''))
        c=country_of(loc)
        if not c: continue
        inferred= filename.endswith('Week1.json') or bool(re.search(r'company|organisation|market|professional base|project base|reported|directory|operating base|confirm|origin',loc,re.I))
        # Explicit profile location wins over a company base mentioned afterwards.
        if re.search(r'\(profile|\(public profile',loc,re.I): inferred=False
        status='Estimated' if inferred else 'Reported'
        k=slug(r.get('profile_url',r.get('url','')))
        evidence={'country':c,'status':status,'location':loc,'sources':r.get('sources',[]),'date':r.get('research_date','2026-11-30'),'basis':'Prior sourced research'}
        if k: research[k]=evidence
        if r.get('company'): company_evidence[key(r['company'])].add(c)

override_path = PRIVATE / 'geo-overrides.json'
overrides = json.load(open(override_path)) if override_path.exists() else {}
research.update(overrides)

def geography(row):
    existing=research.get(slug(row[2]))
    if existing: return existing
    co=norm(row[4]); lower=key(co)
    # A country named in an employer is a work association, never asserted residence.
    explicit=country_of(co)
    if explicit and not any(x in lower for x in ['american chamber','nigerian-american','nigeria, cameroun','united states of africa']):
        return {'country':explicit,'status':'Estimated','location':co,'sources':[],'date':'2026-11-29','basis':'Geographic cue in exported employer'}
    if re.search(r'\b(lagos|abeokuta|ilorin|calabar|ibadan|minna|nigerian)\b|olabisi onabanjo|adekunle ajasin|pan-atlantic',lower):
        return {'country':'Nigeria','status':'Estimated','location':co,'sources':[],'date':'2026-11-29','basis':'Place cue in exported employer or school'}
    candidates=company_evidence.get(lower,set())
    if len(candidates)==1:
        return {'country':next(iter(candidates)),'status':'Estimated','location':co,'sources':[],'date':'2026-12-02','basis':'Employer matched to prior sourced research'}
    return {'country':'Unknown','status':'Unknown','location':'','sources':[],'date':None,'basis':'Insufficient evidence'}

raw=json.load(open(PRIVATE/'connections.json'))['rows']
cells=Counter(); levels=Counter(); geos=Counter(); companies=set(); funcs=Counter()
company_names={}
for i,row in enumerate(raw):
    title=norm(row[5]); company=norm(row[4]); ck=key(company)
    if re.fullmatch(r'freelanc(?:e|er|ing)|self[- ]?employed|self[- ]employment',ck): company='Independent / Freelance'
    elif ck in company_names: company=company_names[ck]
    else: company_names[ck]=company
    if not company: company='Unknown'
    level=seniority(title); fn=function(title); geo=geography(row)
    date=datetime.strptime(row[6].replace('Sept','Sep'),'%d-%b-%y').strftime('%Y-%m')
    if company!='Unknown': companies.add(company)
    cells[(date,company,fn,level,geo['country'],geo['status'],bool(row[3].strip()),bool(row[2].strip()))]+=1
    levels[level]+=1; funcs[fn]+=1; geos[geo['status']]+=1
    audit.append({'row':i+1,'profile_url':row[2],'exported_title':title,'seniority':level,**geo})

metadata={'title':'My Professional Network','connections':len(raw),'followers':2560,'followersAsOf':'2026-12-10',
 'followersSource':'https://www.linkedin.com/mynetwork/network-manager/people-follow/followers',
 'exportThrough':'2026-11-29','builtOn':'2026-12-10','profileLinks':sum(bool(r[2].strip()) for r in raw),
 'companyCoverage':sum(bool(r[4].strip()) for r in raw),'titleCoverage':sum(bool(r[5].strip()) for r in raw),
 'emails':sum(bool(r[3].strip()) for r in raw),'dateOnly':sum(not any(r[:6]) for r in raw),
 'seniorityMethod':'Estimated from exported titles using published seniority categories; not official member labels.',
 'geographyMethod':'Reported locations from prior sourced research plus explicit professional associations. Language alone is not used. Unknown locations stay unknown.',
 'geographyCoverage':dict(geos),'seniorityOrder':SENIORITIES,
 'columns':['month','company','function','seniority','country','geoStatus','hasEmail','hasProfile','n']}
payload={'meta':metadata,'cells':[list(k)+[v] for k,v in sorted(cells.items())]}
(ROOT/'data/network.json').write_text(json.dumps(payload,ensure_ascii=False,separators=(',',':')))
(ROOT/'data/network.js').write_text('window.NETWORK_DATA='+json.dumps(payload,ensure_ascii=False,separators=(',',':'))+';\n')
(PRIVATE/'geography-audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2))
summary={'connections':len(raw),'companies':len(companies),'seniority':dict(levels),'functions':dict(funcs),'geography':dict(geos),'countries':len(set(k[4] for k in cells if k[4]!='Unknown'))}
(ROOT/'docs/coverage.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))
