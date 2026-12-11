"""HUMANOVA Cloud: single-user WSGI web application."""
import hashlib, hmac, html, os, secrets, sqlite3, time, json, tempfile, threading
from pathlib import Path
from urllib.parse import parse_qs, urlencode
from http.cookies import SimpleCookie
from contextlib import closing
import hai
import cognition
import interests
import career_detail
import growth
import skill_quest
import learning_path
import career_coach
import integrations
import video_rescue
import dynamic_learning
import assistant

E = lambda s: html.escape(str(s), quote=True)
CSS = '''*{box-sizing:border-box}body{margin:0;background:#101725;color:#e9eef7;font:16px/1.55 system-ui,sans-serif}a{color:#8de3d5}header{border-bottom:1px solid #30405a;padding:18px 5%;display:flex;align-items:center;justify-content:space-between;gap:15px;flex-wrap:wrap}header strong{letter-spacing:.12em;color:#a2f0de}nav{display:flex;gap:16px;align-items:center;flex-wrap:wrap}main{max-width:1000px;margin:32px auto;padding:0 18px}h1{font-size:clamp(26px,5vw,42px);line-height:1.15;margin:8px 0}h2{font-size:20px;margin:0 0 12px}p{margin:8px 0 16px}.muted,small{color:#a9bad0}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px;margin:22px 0}.panel{background:#192438;border:1px solid #31415c;border-radius:15px;padding:20px;margin-bottom:16px}.metric{font-size:35px;font-weight:700;color:#a2f0de}.kicker{font-size:12px;text-transform:uppercase;letter-spacing:.18em;color:#8de3d5}input,textarea,select,button,.btn{font:inherit;border-radius:8px;padding:10px 12px}input:not([type=checkbox]),textarea,select{display:block;width:100%;margin:6px 0 15px;background:#101725;color:#fff;border:1px solid #61718a}textarea{min-height:130px}button,.btn{background:#a2f0de;color:#10241e;border:0;font-weight:700;cursor:pointer;display:inline-block;text-decoration:none}button.secondary{background:#2e405d;color:#e9eef7}.danger{background:#653c45;color:#fff}label{font-weight:600}form.inline{display:inline}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit}table{border-collapse:collapse;width:100%}th,td{text-align:left;padding:10px;border-bottom:1px solid #34435c} .scroll{overflow:auto}footer{margin:28px 0;color:#a9bad0;font-size:13px}details{margin:10px 0}summary{cursor:pointer;color:#a2f0de}.notice{border-left:3px solid #a2f0de;padding-left:12px}.login{max-width:450px;margin:60px auto}button:focus-visible,a:focus-visible,input:focus-visible{outline:3px solid #f6ce85;outline-offset:2px}'''

CSS += dynamic_learning.CSS + assistant.CSS

class Application:
    def __init__(self, db_path, password, secret, secure=True):
        if len(password) < 16 or len(secret) < 32:
            raise ValueError('HAI_PASSWORD must have 16+ characters and HAI_SECRET 32+ characters')
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.password_hash = hashlib.sha256(password.encode()).digest()
        self.secret = secret.encode(); self.secure = secure
        self.failures = []; self.lock = threading.Lock()
        with closing(hai.connect(self.db_path)) as db:
            db.execute('PRAGMA journal_mode=WAL')

    def sign(self, data):
        return hmac.new(self.secret, data.encode(), hashlib.sha256).hexdigest()

    def issue(self, purpose):
        payload = f'{purpose}.{int(time.time())}.{secrets.token_hex(16)}'
        return payload + '.' + self.sign(payload)

    def valid(self, token, purpose, ttl):
        try:
            p, ts, nonce, sig = token.split('.')
            return p == purpose and 0 <= time.time()-int(ts) <= ttl and hmac.compare_digest(sig.encode(), self.sign('.'.join((p,ts,nonce))).encode())
        except (ValueError, TypeError):
            return False

    def cookie(self, name, value, age):
        return ('Set-Cookie', f'{name}={value}; Path=/; Max-Age={age}; HttpOnly; SameSite=Strict' + ('; Secure' if self.secure else ''))

    def response(self, start, body='', status='200 OK', extra=(), content_type='text/html; charset=utf-8'):
        raw = body.encode() if isinstance(body,str) else body
        start(status,[('Content-Type',content_type),('Content-Length',str(len(raw))),('Cache-Control','no-store'),('X-Content-Type-Options','nosniff'),('X-Frame-Options','DENY'),('Referrer-Policy','no-referrer'),('Content-Security-Policy',"default-src 'none'; script-src 'self'; media-src 'self'; img-src 'self' data:; style-src 'unsafe-inline'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'")]+list(extra))
        return [raw]

    def redirect(self,start,path,extra=()):
        return self.response(start,'','303 See Other',[('Location',path),*extra])

    def page(self, title, body, token=None):
        nav = '' if not token else f'''<nav><a class="assistant-nav" href="/assistant">NOVA</a><a href="/">Overview</a><a href="/cognition">Human DNA</a><a href="/interests">Interests</a><a href="/memory">Cortex</a><a href="/practice">Arena</a><a href="/results">Results</a><a href="/growth">Status Window</a><a href="/quests">Ascension</a><a href="/rescue">Visual rescue</a><a href="/dynamic">NovaLearn</a><a href="/pathways">Learning paths</a><a href="/coach">Evolution</a><a href="/backup">Backup</a><form class="inline" method="post" action="/logout">{self.csrf_field(token)}<button class="secondary">Sign out</button></form></nav>'''
        dock = '<a class="assistant-dock" href="/assistant">NOVA</a>' if token else ''
        return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{E(title)} | HUMANOVA</title><style>{CSS} .product-brand{{display:inline-flex;align-items:center;gap:9px;color:#e2e3ff;letter-spacing:.12em}}</style></head><body><header><strong class="product-brand"><img src="/brand.svg" width="42" height="42" alt=""> HUMANOVA</strong>{nav}</header><main>{body}<footer>HUMANOVA — Intelligence for Human Evolution.</footer></main>{dock}</body></html>'''

    def csrf_field(self,token):
        return f'<input type="hidden" name="csrf" value="{self.sign("csrf:"+token)}">'

    def login_page(self,start,message='',status='200 OK'):
        nonce=self.issue('login')
        body=f'''<div class="panel login"><div class="kicker">Private workspace</div><h1>Human capability lab</h1><p class="muted">Your knowledge, skills and progress, accessible from any device.</p><p>{E(message)}</p><form method="post" action="/login">{self.csrf_field(nonce)}<label for="password">Workspace password</label><input id="password" type="password" name="password" required autocomplete="current-password" maxlength="512"><button>Sign in</button></form></div>'''
        return self.response(start,self.page('Sign in',body),status,[self.cookie('hai_login',nonce,600)])

    def __call__(self,env,start):
        method=env.get('REQUEST_METHOD','GET'); path=env.get('PATH_INFO','/')
        if path=='/brand.svg' and method=='GET':
            mark=Path(__file__).with_name('brand.svg')
            return self.response(start,mark.read_bytes(),content_type='image/svg+xml')
        if path=='/health' and method=='GET':
            try:
                with closing(sqlite3.connect(self.db_path, timeout=2)) as db: db.execute('SELECT COUNT(*) FROM notes').fetchone()
                return self.response(start,'ok\n',content_type='text/plain')
            except sqlite3.Error: return self.response(start,'unavailable','503 Service Unavailable',content_type='text/plain')
        cookies=SimpleCookie()
        try: cookies.load(env.get('HTTP_COOKIE',''))
        except Exception: pass
        token=cookies['hai_session'].value if 'hai_session' in cookies else ''
        authenticated=self.valid(token,'session',43200)
        fields={}
        if method=='POST':
            try:
                length=int(env.get('CONTENT_LENGTH') or '0')
                if not 0<=length<=65536: return self.response(start,'Request too large','413 Payload Too Large')
                if not env.get('CONTENT_TYPE','').startswith('application/x-www-form-urlencoded'): return self.response(start,'Unsupported form','415 Unsupported Media Type')
                fields={k:v[-1] for k,v in parse_qs(env['wsgi.input'].read(length).decode(),keep_blank_values=True,max_num_fields=100).items()}
            except (ValueError,UnicodeError): return self.response(start,'Invalid form','400 Bad Request')
        elif method!='GET': return self.response(start,'Method not allowed','405 Method Not Allowed')
        if path=='/login':
            if method=='GET': return self.redirect(start,'/') if authenticated else self.login_page(start)
            nonce=cookies['hai_login'].value if 'hai_login' in cookies else ''
            if not self.valid(nonce,'login',600) or not hmac.compare_digest(fields.get('csrf','').encode(),self.sign('csrf:'+nonce).encode()):
                return self.login_page(start,'Sign-in form expired. Try again.','403 Forbidden')
            with self.lock:
                now=time.monotonic(); self.failures=[t for t in self.failures if now-t<60]
                if len(self.failures)>=10: return self.login_page(start,'Too many attempts. Try again in one minute.','429 Too Many Requests')
                if not hmac.compare_digest(hashlib.sha256(fields.get('password','').encode()).digest(),self.password_hash):
                    self.failures.append(now); return self.login_page(start,'Incorrect password.','401 Unauthorized')
                self.failures=[]
            return self.redirect(start,'/',[self.cookie('hai_session',self.issue('session'),43200),self.cookie('hai_login','',0)])
        if not authenticated: return self.redirect(start,'/login') if method=='GET' else self.response(start,'Sign in required','401 Unauthorized')
        if method=='POST' and not hmac.compare_digest(fields.get('csrf','').encode(),self.sign('csrf:'+token).encode()):
            return self.response(start,'Invalid form token','403 Forbidden')
        if path=='/logout' and method=='POST': return self.redirect(start,'/login',[self.cookie('hai_session','',0)])
        with closing(hai.connect(self.db_path)) as db:
            return self.route(db,env,start,path,method,fields,token)

    def route(self,db,env,start,path,method,f,t):
        csrf=self.csrf_field(t)
        def page(title,body,status='200 OK'): return self.response(start,self.page(title,body,t),status)
        if path=='/' and method=='GET':
            notes=db.execute('SELECT count(*) FROM notes').fetchone()[0]
            attempts=db.execute('SELECT count(*) FROM attempts').fetchone()[0]
            avg=db.execute("SELECT avg(100.0*score/total) FROM attempts WHERE mode='human' AND total>0").fetchone()[0]
            return page('Overview',f'''<div class="kicker">Human augmentation workspace</div><h1>Build your capability.</h1><p class="notice">Thank you for investing time in your development. Every verified exercise is a chance to understand your progress.</p><p class="muted">Train skills, retrieve knowledge and measure progress without giving up human control.</p><p><a class="btn" href="/assistant">Open NOVA</a></p><div class="grid"><div class="panel"><small>Cortex</small><div class="metric">{notes}</div><a href="/memory">Open memory</a></div><div class="panel"><small>Recorded sessions</small><div class="metric">{attempts}</div><a href="/results">View results</a></div><div class="panel"><small>Unaided mean score</small><div class="metric">{f'{avg:.0f}%' if avg is not None else '—'}</div><small>Exploratory practice data</small></div></div><div class="panel"><h2>Capability lab</h2><p>Practice with hints or compare human, AI and augmented performance using short electronics quizzes.</p><a class="btn" href="/practice">Start a session</a></div><p class="notice">Private development preview. AI benchmark answers are entered manually. The optional assistant model is configured separately.</p>''')
        if path.startswith('/assistant'):
            assistant.init(db)
            try:
                if path=='/assistant/voice.js' and method=='GET': return self.response(start,assistant.VOICE_JS,content_type='application/javascript; charset=utf-8')
                if path=='/assistant' and method=='GET': return page('NOVA',assistant.render(db,csrf))
                if path=='/assistant/send' and method=='POST':
                    assistant.send(db,f); return self.redirect(start,'/assistant')
                if path=='/assistant/note' and method=='POST':
                    hai.add_note(db,assistant.coach.txt(f,'topic',150),assistant.coach.txt(f,'body',4000)); return self.redirect(start,'/assistant')
                if path=='/assistant/journal' and method=='POST':
                    career_coach.event(db,int(f.get('id','')),f); return self.redirect(start,'/assistant')
                if path=='/assistant/clear' and method=='POST':
                    if f.get('confirm')!='1': raise ValueError('Confirm chat deletion.')
                    with db: db.execute('DELETE FROM assistant_chat')
                    return self.redirect(start,'/assistant')
                if path=='/assistant/report' and method=='GET': return page('Development report',assistant.report(db))
                if path=='/assistant/fusion' and method=='GET': return page('Fusion',assistant.fusion(db))
                if path=='/assistant/portfolio' and method=='GET': return page('Capability portfolio',assistant.portfolio(db,csrf))
                if path=='/assistant/portfolio' and method=='POST':
                    assistant.portfolio_update(db,f); return self.redirect(start,'/assistant/portfolio')
                if path=='/assistant/portfolio/export' and method=='GET': return self.response(start,assistant.portfolio_export(db),extra=[('Content-Disposition','attachment; filename="humanova-portfolio.txt"')],content_type='text/plain; charset=utf-8')
                if path=='/assistant/decision' and method in ('GET','POST'): return page('Future decision comparison',assistant.decision(csrf,f if method=='POST' else None))
            except ValueError as ex: return page('Assistant',f'<p>{E(ex)}</p><a href="/assistant">Return to assistant</a>','400 Bad Request')
        if path.startswith('/dynamic'):
            dynamic_learning.init(db)
            try:
                if path=='/dynamic' and method=='GET': return page('NovaLearn',dynamic_learning.render(db,csrf,topic_prefill=parse_qs(env.get('QUERY_STRING','')).get('topic',[''])[0]))
                if path=='/dynamic/new' and method=='POST':
                    i=dynamic_learning.make(db,f); return self.redirect(start,f'/dynamic/view?id={i}')
                if path=='/dynamic/view' and method=='GET':
                    i=int(parse_qs(env.get('QUERY_STRING','')).get('id',[''])[0]); return page('Dynamic lesson',dynamic_learning.render(db,csrf,i))
                if path in ('/dynamic/check','/dynamic/sim','/dynamic/delete') and method=='POST':
                    i=int(f.get('id',''))
                    if path.endswith('/delete'):
                        dynamic_learning.delete(db,i,f); return self.redirect(start,'/dynamic')
                    if path.endswith('/check'): return page('Learning feedback',dynamic_learning.render(db,csrf,i,feedback=dynamic_learning.check(db,i,f)))
                    return page('Simulation',dynamic_learning.render(db,csrf,i,f))
            except ValueError as ex: return page('Check your input',f'<p>{E(ex)}</p><a href="/dynamic">Return to dynamic learning</a>','400 Bad Request')
        if path.startswith('/rescue'):
            video_rescue.init(db)
            try:
                if path.startswith('/rescue/video/') and method=='GET':
                    data=video_rescue.media(path)
                    if data is None: return self.response(start,'Not found','404 Not Found')
                    import re
                    rng=env.get('HTTP_RANGE','')
                    if rng:
                        m=re.fullmatch(r'bytes=(\d*)-(\d*)',rng)
                        if not m or not any(m.groups()): return self.response(start,'','416 Range Not Satisfiable',[('Content-Range',f'bytes */{len(data)}')])
                        a,b=m.groups(); lo=int(a) if a else max(0,len(data)-int(b)); hi=min(len(data)-1,int(b)) if a and b else len(data)-1
                        if lo>hi or lo>=len(data): return self.response(start,'','416 Range Not Satisfiable',[('Content-Range',f'bytes */{len(data)}')])
                        return self.response(start,data[lo:hi+1],'206 Partial Content',[('Content-Range',f'bytes {lo}-{hi}/{len(data)}'),('Accept-Ranges','bytes')],content_type='video/mp4')
                    return self.response(start,data,extra=[('Accept-Ranges','bytes')],content_type='video/mp4')
                if path=='/rescue' and method=='GET':
                    topic=parse_qs(env.get('QUERY_STRING','')).get('topic',[''])[0]
                    return page('Visual rescue',video_rescue.render(db,csrf,topic))
                if path=='/rescue/search' and method=='POST':
                    topic=f.get('topic','').strip()[:120]
                    if not topic: raise ValueError('Enter a concept.')
                    return page('Short video suggestions',video_rescue.render(db,csrf,topic,video_rescue.search(topic)))
                if path=='/rescue/check' and method=='POST':
                    topic=f.get('topic','').strip()[:120]
                    return page('Visual learning feedback',video_rescue.render(db,csrf,topic,feedback=video_rescue.check(db,topic,f.get('answer',''))))
            except ValueError as ex: return page('Visual rescue',f'<p>{E(ex)}</p><a href="/rescue">Return to visual rescue</a>','400 Bad Request')
        if path.startswith('/coach'):
            career_coach.init(db)
            try:
                if path=='/coach' and method=='GET': return page('Evolution',career_coach.dash(db,csrf))
                if path=='/coach/add' and method=='POST':
                    i=career_coach.add_role(db,f); return self.redirect(start,f'/coach/view?id={i}')
                if path=='/coach/view' and method=='GET':
                    i=int(parse_qs(env.get('QUERY_STRING','')).get('id',[''])[0]); return page('Role growth',career_coach.render(db,i,csrf))
                if path in ('/coach/event','/coach/node','/coach/delete','/coach/event-delete') and method=='POST':
                    i=int(f.get('id',''))
                    if path.endswith('/event'): career_coach.event(db,i,f)
                    elif path.endswith('/node'): career_coach.node(db,i,f)
                    elif path.endswith('/event-delete'):
                        career_coach.role(db,i)
                        with db: db.execute('DELETE FROM coach_events WHERE id=? AND role_id=?',(int(f.get('event_id','')),i))
                    else:
                        if f.get('confirm')!='1': raise ValueError('Confirm deletion.')
                        career_coach.delete(db,i); return self.redirect(start,'/coach')
                    return self.redirect(start,f'/coach/view?id={i}')
                if path=='/coach/material' and method in ('GET','POST'): return page('Material intelligence',integrations.analyse_material(f,csrf) if method=='POST' else integrations.material(csrf))
                if path=='/coach/opportunities' and method in ('GET','POST'): return page('Horizon',integrations.search(f,csrf) if method=='POST' else integrations.opportunities(csrf))
            except ValueError as ex: return page('Check your input',f'<p>{E(ex)}</p><a href="/coach">Return to professional growth</a>','400 Bad Request')
        if path.startswith('/pathways'):
            learning_path.init(db); skill_quest.init(db)
            try:
                if path=='/pathways' and method=='GET': return page('Learning paths',learning_path.dashboard(db,csrf))
                if path=='/pathways/save' and method=='POST':
                    i=learning_path.save(db,f); return self.redirect(start,f'/pathways/view?id={i}')
                if path=='/pathways/view' and method=='GET':
                    i=int(parse_qs(env.get('QUERY_STRING','')).get('id',[''])[0]); return page('Learning path',learning_path.render(db,i,csrf))
                if path=='/pathways/log' and method=='POST':
                    i=int(f.get('id','')); learning_path.log(db,i,f); return self.redirect(start,f'/pathways/view?id={i}')
                if path=='/pathways/delete' and method=='POST':
                    learning_path.delete(db,int(f.get('id','')),f); return self.redirect(start,'/pathways')
            except ValueError as ex: return page('Check your input',f'<p>{E(ex)}</p><a href="/pathways">Return to learning paths</a>','400 Bad Request')
        if path.startswith('/quests'):
            skill_quest.init(db)
            try:
                if path=='/quests' and method=='GET': return page('Skill status',skill_quest.dashboard(db,csrf))
                if path=='/quests/add' and method=='POST':
                    i=skill_quest.add(db,f); return self.redirect(start,f'/quests/lesson?id={i}')
                if path=='/quests/lesson' and method=='GET':
                    i=int(parse_qs(env.get('QUERY_STRING','')).get('id',[''])[0]); return page('Learning quest',skill_quest.render(db,i,csrf))
                if path=='/quests/act' and method=='POST':
                    i=int(f.get('id','')); message=skill_quest.act(db,i,f); return page('Quest feedback',skill_quest.render(db,i,csrf,message))
                if path=='/quests/delete' and method=='POST':
                    skill_quest.delete(db,int(f.get('id','')),f); return self.redirect(start,'/quests')
            except ValueError as ex: return page('Check your input',f'<p>{E(ex)}</p><a href="/quests">Return to skill quests</a>','400 Bad Request')
        if path=='/growth' and method=='GET':
            interests.init(db); cognition.init(db)
            profile=interests.profile(db) or {}
            return page('Growth and evidence',growth.render(db,profile.get('detail') or {},interests.CAREERS.get(profile.get('primary')) or interests.active(db)))
        if path.startswith('/interests'):
            interests.init(db)
            try:
                if path=='/interests' and method=='GET': return page('Interests',interests.dashboard(db,csrf))
                if path=='/interests' and method=='POST':
                    interests.save(db,f); return self.redirect(start,'/interests')
                if path=='/interests/detail' and method=='GET': return page('Career specialization',career_detail.render(interests.profile(db),csrf,interests.CAREERS))
                if path=='/interests/detail' and method=='POST':
                    interests.save_detail(db,f); return self.redirect(start,'/interests')
                if path=='/interests/delete' and method=='POST':
                    with db: db.execute('DELETE FROM interest_profile')
                    return self.redirect(start,'/interests')
            except ValueError as ex: return page('Check your input',f'<p>{E(ex)}</p><a href="/interests">Return to interests</a>','400 Bad Request')
        if path.startswith('/cognition'):
            cognition.init(db)
            try:
                if path=='/cognition' and method=='GET': return page('Human DNA',cognition.dashboard(db,csrf))
                if path=='/cognition' and method=='POST':
                    if cognition.profile(db): raise ValueError('Delete the existing profile before starting a new assessment.')
                    cognition.save(db,f); return self.redirect(start,'/cognition')
                if path=='/cognition/practice' and method=='POST':
                    ok,principle,answer=cognition.practice(db,f)
                    return page('Practice feedback',f'<h1>{"Correct" if ok else "Keep practicing"}</h1><p>{E(principle)}</p><p>Answer: {E(answer)}</p><a href="/cognition">Continue learning</a> · <a href="/rescue">Still unclear? Try a short video</a>')
                if path=='/cognition/delete' and method=='POST':
                    with db:
                        db.execute('DELETE FROM learner_practice'); db.execute('DELETE FROM learner_profiles')
                    return self.redirect(start,'/cognition')
            except ValueError as ex: return page('Check your input',f'<p>{E(ex)}</p><a href="/cognition">Return to intelligence lab</a>','400 Bad Request')
        if path=='/memory' and method=='GET':
            term=parse_qs(env.get('QUERY_STRING','')).get('q',[''])[0][:500]
            rows=hai.search_notes(db,term)
            cards=''.join(f'<div class="panel"><h2>{E(topic)}</h2><pre>{E(body)}</pre><form method="post" action="/memory/delete">{csrf}<input type="hidden" name="id" value="{i}"><button class="danger">Delete note</button></form></div>' for i,topic,body in rows)
            return page('Memory',f'''<h1>Cortex</h1><div class="panel"><h2>Save knowledge</h2><form method="post" action="/memory/add">{csrf}<label>Topic<input name="topic" required maxlength="200"></label><label>Note<textarea name="body" required maxlength="12000"></textarea></label><button>Save note</button></form></div><form action="/memory" method="get"><label>Search notes<input name="q" value="{E(term)}" maxlength="500" placeholder="Search topic or text"></label><button class="secondary">Search</button></form><p class="muted">Up to 50 latest matching notes.</p>{cards or '<p>No matching notes.</p>'}''')
        if path=='/memory/add' and method=='POST':
            topic=f.get('topic',''); body=f.get('body','')
            if len(topic)>200 or len(body)>12000 or not topic.strip() or not body.strip(): return page('Invalid note','<p>Enter a topic and note within the length limits.</p><a href="/memory">Return</a>','400 Bad Request')
            hai.add_note(db,topic,body); return self.redirect(start,'/memory')
        if path=='/memory/delete' and method=='POST':
            try: hai.delete_note(db,int(f.get('id','')))
            except ValueError: return page('Invalid note','<p>Invalid note ID.</p>','400 Bad Request')
            return self.redirect(start,'/memory')
        if path=='/practice' and method=='GET':
            return page('Practice','''<h1>Arena</h1><p>Choose guided practice or a benchmark. Benchmark modes are self-reported.</p><div class="panel"><form action="/quiz" method="get"><label>Mode<select name="mode"><option value="guided">Guided practice (hints and feedback)</option><option value="human">Human, no aids</option><option value="ai">AI only (manual answer entry)</option><option value="augmented">Human + permitted tools</option></select></label><label>Question form<select name="form"><option>A</option><option>B</option></select></label><button>Begin quiz</button></form></div><p class="muted">Use Form A for learning and an unseen Form B for a preliminary transfer test. Repeated exposure and unequal difficulty limit conclusions.</p>''')
        if path=='/quiz' and method in ('GET','POST'):
            vals={k:v[-1] for k,v in parse_qs(env.get('QUERY_STRING','')).items()} if method=='GET' else f
            mode=vals.get('mode',''); form=vals.get('form','')
            if mode not in ('guided','human','ai','augmented') or form not in ('A','B'): return page('Invalid quiz','<a href="/practice">Choose a valid quiz</a>','400 Bad Request')
            questions=hai.QUESTIONS if form=='A' else hai.TRANSFER
            if method=='GET':
                ticket=self.issue('quiz_'+mode+'_'+form)
                items=''
                for i,(topic,prompt,accepted,hint,explanation) in enumerate(questions):
                    hint_ui=f'<details><summary>Reveal hint</summary><p>{E(hint)}</p><label><input type="checkbox" name="h{i}" value="1"> I used this hint</label></details>' if mode=='guided' else ''
                    items+=f'<div class="panel"><div class="kicker">{E(topic)}</div><label for="a{i}">{i+1}. {E(prompt)}</label><input id="a{i}" name="a{i}" required maxlength="200" autocomplete="off">{hint_ui}</div>'
                return page('Quiz',f'<h1>{E(mode.title())} · Form {form}</h1><form method="post" action="/quiz">{csrf}<input type="hidden" name="mode" value="{mode}"><input type="hidden" name="form" value="{form}"><input type="hidden" name="ticket" value="{ticket}">{items}<button>Submit answers</button></form>')
            ticket=f.get('ticket','')
            if not self.valid(ticket,'quiz_'+mode+'_'+form,7200): return page('Expired quiz','<a href="/practice">Start a new quiz</a>','400 Bad Request')
            score=hints=0; detail=[]; feedback=''
            for i,(topic,prompt,accepted,hint,explanation) in enumerate(questions):
                answer=f.get(f'a{i}','')
                if not answer.strip() or len(answer)>200: return page('Invalid answer','<a href="/practice">Start a new quiz</a>','400 Bad Request')
                ok=hai.correct(answer,accepted); used=mode=='guided' and f.get(f'h{i}')=='1'; score+=int(ok); hints+=int(used)
                detail.append({'topic':topic,'correct':ok,'hint':used})
                if mode=='guided': feedback+=f'<div class="panel"><h2>{E(topic)}: {"Correct" if ok else "Review"}</h2><p>{E(explanation)}</p>'+('' if ok else f'<p><a href="{E(video_rescue.link("digital logic" if topic=="Logic" else "frequency" if topic=="Timing" else topic))}">Try a short video explanation</a></p>')+'</div>'
            elapsed=max(0,time.time()-int(ticket.split('.')[1]))
            # Reject replay of a submitted quiz ticket, even after browser refresh.
            with db:
                db.execute('CREATE TABLE IF NOT EXISTS submitted_quizzes (ticket TEXT PRIMARY KEY)')
                try: db.execute('INSERT INTO submitted_quizzes VALUES (?)',(hashlib.sha256(ticket.encode()).hexdigest(),))
                except sqlite3.IntegrityError: return self.redirect(start,'/results')
                db.execute('INSERT INTO attempts(mode,form,score,total,hints,seconds,detail) VALUES (?,?,?,?,?,?,?)',(mode,form,score,len(questions),hints,elapsed,json.dumps(detail)))
            return page('Quiz result',f'<h1>Session complete</h1><div class="panel"><div class="metric">{score}/{len(questions)}</div><p>{hints} self-reported hints · {elapsed:.1f} seconds</p><a href="/results">View history</a></div>{feedback}<a href="/practice">New session</a>')
        if path=='/results' and method=='GET':
            rows=db.execute('SELECT created,mode,form,score,total,hints,seconds FROM attempts ORDER BY id DESC LIMIT 100').fetchall()
            table=''.join(f'<tr><td>{E(date)}</td><td>{E(mode)}</td><td>{E(form)}</td><td>{score}/{total}</td><td>{hints}</td><td>{seconds:.1f}</td></tr>' for date,mode,form,score,total,hints,seconds in rows)
            return page('Results',f'<h1>Capability results</h1><p>Latest 100 sessions. Modes and hint usage are self-reported; timing includes manual entry. These results do not establish superiority over AI.</p><div class="panel scroll"><table><thead><tr><th>UTC date</th><th>Mode</th><th>Form</th><th>Score</th><th>Hints</th><th>Seconds</th></tr></thead><tbody>{table}</tbody></table></div>')
        if path=='/backup' and method=='GET':
            return page('Backup',f'<h1>Own your data</h1><div class="panel"><p>Download a consistent SQLite snapshot of your notes and results for migration or backup. The file contains plaintext private data; store it securely.</p><form action="/backup" method="post">{csrf}<button>Download database</button></form></div>')
        if path=='/backup' and method=='POST':
            with tempfile.TemporaryDirectory() as tmp:
                target=Path(tmp)/'hai.db'
                with closing(sqlite3.connect(target)) as out: db.backup(out)
                if target.stat().st_size>50*1024*1024: return page('Backup too large','<p>Use server-side backup for databases larger than 50 MB.</p>','413 Payload Too Large')
                data=target.read_bytes()
            return self.response(start,data,extra=[('Content-Disposition','attachment; filename="hai.db"')],content_type='application/octet-stream')
        return page('Not found','<h1>Not found</h1><a href="/">Return home</a>','404 Not Found')

def create_app():
    if os.environ.get('HAI_MULTI_USER')=='1':
        from multiuser import MultiUser
        return MultiUser(os.environ.get('HAI_USERS_DIR','data/accounts'),os.environ.get('HAI_SECRET',''),os.environ.get('HAI_SECURE_COOKIE','1')!='0')
    return Application(os.environ.get('HAI_DB_PATH','data/hai.db'),os.environ.get('HAI_PASSWORD',''),os.environ.get('HAI_SECRET',''),os.environ.get('HAI_SECURE_COOKIE','1')!='0')

if __name__=='__main__':
    from wsgiref.simple_server import make_server
    if os.environ.get('HAI_SECURE_COOKIE')!='0': raise SystemExit('For local HTTP testing only, set HAI_SECURE_COOKIE=0. Use HTTPS in production.')
    with make_server('127.0.0.1',8080,create_app()) as server:
        print('Local preview: http://127.0.0.1:8080'); server.serve_forever()
