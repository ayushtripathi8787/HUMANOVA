"""Opt-in public metadata and job search. No scraping, arbitrary URLs or secret disclosure."""
import os,json,re,urllib.request,urllib.parse,datetime,statistics
from career_coach import E, field
import skill_quest

def fetch(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'Accept':'application/json','User-Agent':'HUMANOVA/1.0'}),timeout=10) as r:
            raw=r.read(2_000_001)
            if len(raw)>2_000_000: raise ValueError('Provider response exceeds size limit.')
            return json.loads(raw)
    except (OSError,ValueError) as ex: raise ValueError('Provider request failed. Check credentials, availability and quota.') from ex

def video_id(s):
    if re.fullmatch(r'[A-Za-z0-9_-]{11}',s): return s
    try:
        u=urllib.parse.urlsplit(s); host=u.hostname; p=u.path.strip('/').split('/')
        if host=='youtu.be': v=p[0]
        elif host in ('youtube.com','www.youtube.com','m.youtube.com'):
            v=urllib.parse.parse_qs(u.query).get('v',[''])[0] if u.path=='/watch' else p[1] if len(p)==2 and p[0] in ('shorts','embed','live') else ''
        else: v=''
    except ValueError: v=''
    if not re.fullmatch(r'[A-Za-z0-9_-]{11}',v): raise ValueError('Enter a supported YouTube video link or ID.')
    return v

def metadata(s):
    v=video_id(s); k=os.getenv('YOUTUBE_API_KEY')
    if not k: raise ValueError('YouTube API key not configured. You can still analyse your own notes.')
    data=fetch('https://www.googleapis.com/youtube/v3/videos?'+urllib.parse.urlencode({'part':'snippet,contentDetails','id':v,'key':k})); items=data.get('items',[])
    if not items: raise ValueError('Video unavailable.')
    x=items[0]; sn=x.get('snippet',{}); cd=x.get('contentDetails',{})
    return {'title':sn.get('title',''),'description':sn.get('description',''),'duration':cd.get('duration',''),'caption':cd.get('caption','unknown')}

def material(csrf,result='',url='',notes=''):
    return f'''<h1>Course &amp; video intelligence</h1><p>Use authorized notes, transcripts or syllabus text. Optional YouTube lookup retrieves public title, description and duration, not actual captions or audio. Extracted concepts are candidate keywords, not verified learning outcomes.</p><div class="panel"><form method="post" action="/coach/material">{csrf}{field('url','YouTube video link (optional)',val=url,req=False)}<label><input type="checkbox" name="lookup" value="1"> Retrieve public metadata using the configured provider</label><label>Course syllabus, authorized transcript or notes<textarea name="notes" maxlength="16000">{E(notes)}</textarea></label><button>Analyse material</button></form></div>{result}<p><a href="/quests">Create a learning quest</a> · <a href="/pathways">Compare course coverage and study time</a></p>'''

def analyse_material(f,csrf):
    notes=f.get('notes','').strip(); url=f.get('url','').strip(); res=''; text=notes
    if len(notes)>16000 or len(url)>1000: raise ValueError('Input too long.')
    if f.get('lookup')=='1':
        m=metadata(url); res=f'<div class="panel"><h2>{E(m["title"])}</h2><p>Duration: {E(m["duration"])} · Captions flag: {E(m["caption"])}</p><pre>{E(m["description"])}</pre><p>Public metadata only; no transcript retrieval.</p></div>'
        if not text: text=m['title']+'\n'+m['description']
    if not text: raise ValueError('Supply learning material or request public metadata.')
    keys, excerpts,topics=skill_quest.analyse(text); res+=f'<div class="panel"><h2>Candidate concepts</h2><p>{E(", ".join(keys))}</p><h2>Key excerpts</h2><pre>{E(chr(10).join(excerpts))}</pre><p>Available checked quest topics: {E(", ".join(topics) or "None matched; use a manual assessment.")}</p><p>Next: confirm the concepts, test recall, then solve an unfamiliar task. Metadata alone cannot establish course coverage.</p></div>'
    return material(csrf,res,url,notes)

def jobs(country,query,where):
    if country not in {'in','gb','us','au','ca','de','fr','nl','nz','sg','za','br','at','it','pl','es','mx'}: raise ValueError('Choose a supported country code.')
    if not query.strip() or len(query)>120 or len(where)>120: raise ValueError('Check search fields.')
    aid=os.getenv('ADZUNA_APP_ID'); ak=os.getenv('ADZUNA_APP_KEY')
    if not aid or not ak: raise ValueError('Live search not configured. Set Adzuna credentials.')
    data=fetch('https://api.adzuna.com/v1/api/jobs/'+country+'/search/1?'+urllib.parse.urlencode({'app_id':aid,'app_key':ak,'results_per_page':20,'what':query,'where':where,'content-type':'application/json'}))
    return data.get('results',[])[:20],data.get('count')

def opportunities(csrf,result=''):
    return f'''<h1>Horizon</h1><p>Search on demand using Adzuna. Only your search keywords and location are sent, not your private work journal. Listings may expire; salary figures are not personal earnings predictions.</p><div class="panel"><form action="/coach/opportunities" method="post">{csrf}{field('country','Country code (e.g. in, gb, us)',val='in')}{field('query','Role or skill to search')}{field('where','City or region',req=False)}<button>Search live listings</button></form></div>{result}'''

def search(f,csrf):
    rows,count=jobs(f.get('country','').lower(),f.get('query',''),f.get('where','')); cards=''; salaries=[]
    for x in rows:
        u=x.get('redirect_url',''); safe=urllib.parse.urlsplit(u).scheme=='https' if isinstance(u,str) else False
        link=f'<a href="{E(u)}" rel="noreferrer">Provider listing</a>' if safe else ''
        lo=x.get('salary_min'); hi=x.get('salary_max'); estimated=str(x.get('salary_is_predicted','')).lower()!='0'
        sal='Not supplied'
        if isinstance(lo,(int,float)) and isinstance(hi,(int,float)) and 0<=lo<=hi:
            sal=f'{lo:,.0f}–{hi:,.0f} (provider currency/period; '+('predicted or unconfirmed' if estimated else 'reported')+')'
            if not estimated: salaries.append((lo+hi)/2)
        cards+=f'<div class="panel"><h2>{E(x.get("title","Untitled"))}</h2><p>{E(x.get("company",{}).get("display_name",""))} · {E(x.get("location",{}).get("display_name",""))}</p><p>Salary: {E(sal)} · Posted: {E(x.get("created","Unknown"))}</p><p>{E(x.get("description",""))}</p>{link}</div>'
    stamp=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'); summary=f'<p>Retrieved {E(stamp)} · provider total: {E(count)} · showing {len(rows)}. <a href="https://www.adzuna.com/">Source: Adzuna</a></p>'
    if salaries: summary+=f'<p>Median midpoint of {len(salaries)} reported salary ranges on this page: {statistics.median(salaries):,.0f} in provider units. Small, nonrepresentative sample; verify currency and period on the listings.</p>'
    return opportunities(csrf,summary+(cards or '<p>No listings returned.</p>'))
