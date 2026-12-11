"""Short visual explanations, optional provider search, and follow-up checks."""
import os, re, html
from pathlib import Path
from urllib.parse import urlencode
import integrations
E=lambda s:html.escape(str(s),quote=True)
# Each check is distinct from the existing quest question.
TOPICS={
 'digital-logic':('Digital logic','digital logic AND NAND gates','An AND gate receives 0 and 1. What does its output equal?',('0',),'Both inputs must be 1 for AND to output 1.'),
 'ohm-law':('Ohm law','Ohm law voltage current resistance','At 9 V across a 3000 ohm resistor, what is current in mA?',('3','3 ma','3ma'),'I = 9/3000 A = 3 mA.'),
 'gpio':('GPIO','microcontroller GPIO input output','A pin reads a switch state. Is it input or output?',('input',),'Reading a signal requires an input.'),
 'binary':('Binary','binary place values conversion','Convert decimal 9 to binary.',('1001',),'9 = 8 + 1, giving 1001.'),
 'frequency':('Frequency','frequency period waveform','A waveform repeats every 0.2 seconds. Frequency in Hz?',('5','5 hz','5hz'),'1/0.2 = 5 Hz.')}

def init(db):
    db.execute('CREATE TABLE IF NOT EXISTS rescue_attempts(id INTEGER PRIMARY KEY, topic TEXT NOT NULL, correct INTEGER NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP)')
    db.commit()

def topic_slug(text):
    norm=re.sub(r'[^a-z0-9]+',' ',text.casefold()).strip()
    for key,vals in TOPICS.items():
        if re.search(r'\b'+re.escape(vals[0].casefold())+r'\b',norm): return key
    return ''

def seconds(s):
    m=re.fullmatch(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?',s)
    return sum(int(x or 0)*n for x,n in zip(m.groups(),(3600,60,1))) if m else 0

def search(topic):
    key=os.getenv('YOUTUBE_API_KEY')
    if not key: raise ValueError('Video search is not configured; use the local clip or open the manual search link.')
    base='https://www.googleapis.com/youtube/v3/'
    result=integrations.fetch(base+'search?'+urlencode({'part':'snippet','type':'video','videoDuration':'short','safeSearch':'strict','maxResults':8,'q':topic+' explained beginner animation','key':key}))
    ids=[x.get('id',{}).get('videoId','') for x in result.get('items',[])]
    ids=[x for x in ids if isinstance(x,str) and re.fullmatch(r'[A-Za-z0-9_-]{11}',x)]
    if not ids: return []
    data=integrations.fetch(base+'videos?'+urlencode({'part':'snippet,contentDetails','id':','.join(ids),'key':key}))
    rows=[]
    for item in data.get('items',[]):
        vid=item.get('id',''); duration=seconds(item.get('contentDetails',{}).get('duration',''))
        if vid in ids and 15<=duration<=240:
            sn=item.get('snippet',{}); rows.append((vid,sn.get('title','Untitled'),sn.get('channelTitle',''),duration))
    return rows[:3]

def link(topic):
    return '/rescue?'+urlencode({'topic':topic})

def render(db,csrf,topic='',results=None,feedback=''):
    topic=topic.strip()[:120]; slug=topic_slug(topic); content=''
    if slug:
        title,query,prompt,_,_=TOPICS[slug]
        content=f'''<div class="panel"><div class="kicker">Visual rescue · 32 seconds</div><h2>{E(title)}</h2><video controls playsinline preload="metadata" style="width:100%;max-width:720px" src="/rescue/video/{slug}.mp4">Your browser cannot play this video.</video><p>Original HUMANOVA visual micro-lesson with on-screen explanations; no narration. Pause or replay whenever useful.</p></div><div class="panel"><h2>Try a new question</h2><p>{E(prompt)}</p><form method="post" action="/rescue/check">{csrf}<input type="hidden" name="topic" value="{E(topic)}"><label>Answer<input required name="answer" maxlength="100" autocomplete="off"></label><button>Check understanding</button></form><p class="notice">{E(feedback)}</p></div>'''
    elif topic:
        content='<div class="panel"><h2>Find another explanation</h2><p>No local clip or checked question for this concept yet. Search for a short video or revisit the prerequisite; explain the idea in your own words afterward.</p></div>'
    if topic:
        url='https://www.youtube.com/results?'+urlencode({'search_query':topic+' explained in 3 minutes animation'})
        content+=f'''<div class="panel"><h2>Other short explanations</h2><p>Only the concept you enter is sent to YouTube when you request a search. External suggestions are metadata matches, not educationally verified.</p><form method="post" action="/rescue/search">{csrf}<input type="hidden" name="topic" value="{E(topic)}"><button>Find videos under four minutes</button></form><p><a href="{E(url)}" rel="noreferrer" target="_blank">Open manual YouTube search</a> (duration not verified)</p>'''
        if results is not None:
            content+=''.join(f'<p><a href="https://www.youtube.com/watch?v={v}" rel="noreferrer" target="_blank">{E(t)}</a> · {E(c)} · {d//60}:{d%60:02d}</p>' for v,t,c,d in results) or '<p>No matching short videos returned.</p>'
        content+='</div>'
    return f'''<div class="kicker">HUMANOVA / adaptive learning</div><h1>Visual rescue</h1><p>Still struggling after reading or an explanation? Try a short visual lesson. Changing the explanation is part of learning, not a failure.</p><div class="panel"><form method="get" action="/rescue"><label>Concept you are struggling with<input name="topic" required maxlength="120" value="{E(topic)}" list="rescue-topics"></label><datalist id="rescue-topics">{''.join(f'<option value="{E(v[0])}">' for v in TOPICS.values())}</datalist><button>Find a visual explanation</button></form></div>{content}<p><a href="{E('/dynamic?'+urlencode({'topic':topic}))}">Try dynamic learning and simulations</a> · <a href="/quests">Return to skill quests</a></p>'''

def check(db,topic,answer):
    slug=topic_slug(topic)
    if not slug or not answer.strip() or len(answer)>100: raise ValueError('Choose an available concept and enter an answer.')
    v=TOPICS[slug]; ok=answer.strip().casefold() in v[3]
    with db: db.execute('INSERT INTO rescue_attempts(topic,correct) VALUES(?,?)',(slug,int(ok)))
    return ('Correct. '+v[4]+' Try a different application in your original quest before claiming mastery.' if ok else 'Not quite yet. '+v[4]+' Replay the clip or try a different explanation. No XP is lost.')

def media(path):
    name=path.removeprefix('/rescue/video/').removesuffix('.mp4')
    if name not in TOPICS or path!=f'/rescue/video/{name}.mp4': return None
    p=Path(__file__).with_name('microvideos')/(name+'.mp4')
    return p.read_bytes() if p.is_file() else None
