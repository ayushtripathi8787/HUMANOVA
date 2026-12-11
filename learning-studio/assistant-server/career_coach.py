"""Multi-role evidence journal and transparent growth recommendations."""
import html, json, math, re
from collections import Counter
from learning_path import PATHS, key
import skill_quest
E=lambda x:html.escape(str(x),quote=True)
RULES={
 'technical debugging':('debug,bug,fault,error,troubleshoot,diagnos','Reproduce a fault, isolate one variable, record the root cause and retest.','Reduce rework; improve reliability.'),
 'technical design':('design,pcb,circuit,firmware,prototype,hardware','Create a small design with explicit requirements, test cases and a revision log.','Build portfolio assets and improve product quality.'),
 'research and evidence':('research,compare,evidence,datasheet,study,analysis','Compare three sources; record assumptions, missing evidence and a recommendation.','Improve technical decisions and research outputs.'),
 'communication':('communication,present,explain,email,meeting,client,argument','Write a one-page decision brief and ask a colleague for feedback.','Improve clarity, coordination and stakeholder trust.'),
 'planning and prioritization':('deadline,time,delay,priority,overload,schedule,planning','Split a task into milestones, estimate effort and compare actual completion.','Reduce avoidable delays and protect study time.'),
 'commercial and negotiation':('vendor,supplier,quotation,price,cost,sales,negotiat,budget','Compare total cost, technical fit and delivery risk before a purchase recommendation.','Support better procurement and commercial decisions.'),
 'verification and quality':('test,verification,quality,accuracy,validation,compliance','Define acceptance criteria and run a repeatable test with a recorded result.','Reduce defects and support reliable evidence.'),
 'programming':('code,coding,program,software,python,algorithm','Implement a small function without copying, write tests and explain the logic.','Improve independent development and reusable code.')}

def init(db):
    db.executescript('''CREATE TABLE IF NOT EXISTS coach_roles(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT NOT NULL,field TEXT NOT NULL,goal TEXT NOT NULL,hours REAL NOT NULL,budget REAL NOT NULL,currency TEXT NOT NULL,access TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS coach_events(id INTEGER PRIMARY KEY AUTOINCREMENT,role_id INTEGER NOT NULL,kind TEXT NOT NULL,description TEXT NOT NULL,skill TEXT NOT NULL,outcome TEXT NOT NULL,created TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS coach_nodes(id INTEGER PRIMARY KEY AUTOINCREMENT,role_id INTEGER NOT NULL,skill TEXT NOT NULL,prerequisite TEXT NOT NULL,state TEXT NOT NULL,UNIQUE(role_id,skill));''')

def txt(f,k,n,required=True):
    v=f.get(k,'').strip()
    if (required and not v) or len(v)>n: raise ValueError('Check '+k.replace('_',' ')+'.')
    return v

def num(f,k,hi):
    try: x=float(f.get(k,''))
    except (TypeError,ValueError): raise ValueError('Enter a valid '+k+'.')
    if not math.isfinite(x) or not 0<=x<=hi: raise ValueError('Check '+k+'.')
    return x

def role(db,i):
    r=db.execute('SELECT id,title,field,goal,hours,budget,currency,access FROM coach_roles WHERE id=?',(i,)).fetchone()
    if not r: raise ValueError('Role not found.')
    return r

def add_role(db,f):
    vals=[txt(f,'title',120),txt(f,'field',120),txt(f,'goal',400),num(f,'hours',60),num(f,'budget',100000000),txt(f,'currency',8),txt(f,'access',500,False)]
    with db:
        i=db.execute('INSERT INTO coach_roles(title,field,goal,hours,budget,currency,access) VALUES(?,?,?,?,?,?,?)',vals).lastrowid
        topics=next((p for k,p in PATHS.items() if key(k)==key(vals[1])),[])
        for j,(s,_) in enumerate(topics): db.execute('INSERT INTO coach_nodes(role_id,skill,prerequisite,state) VALUES(?,?,?,?)',(i,s,topics[j-1][0] if j else '', 'Not assessed'))
    return i

def tags(desc,skill=''):
    text=(desc+' '+skill).casefold(); found=[s for s,(words,_,_) in RULES.items() if any(w in text for w in words.split(','))]
    if skill.strip() and key(skill) not in [key(s) for s in found]: found.insert(0,skill.strip())
    return found or ['Clarify task-specific skill']

def event(db,i,f):
    role(db,i); kind=f.get('kind','')
    if kind not in ('Achievement','Problem','Progress','Independent demonstration'): raise ValueError('Choose an event type.')
    desc=txt(f,'description',3000); skill=txt(f,'skill',100,False); outcome=txt(f,'outcome',800,False)
    with db:
        db.execute('INSERT INTO coach_events(role_id,kind,description,skill,outcome) VALUES(?,?,?,?,?)',(i,kind,desc,skill,outcome))
        for s in tags(desc,skill): db.execute('INSERT OR IGNORE INTO coach_nodes(role_id,skill,prerequisite,state) VALUES(?,?,?,?)',(i,s,'','Not assessed'))

def report(db,i):
    rows=db.execute('SELECT id,kind,description,skill,outcome,created FROM coach_events WHERE role_id=? ORDER BY id DESC',(i,)).fetchall(); strengths=Counter(); gaps=Counter()
    for _,k,d,s,o,_ in rows:
        for t in tags(d,s):
            if k=='Problem': gaps[t]+=1
            elif k in ('Achievement','Independent demonstration'): strengths[t]+=1
    return rows,strengths,gaps

def node(db,i,f):
    role(db,i); s=txt(f,'skill',100); p=txt(f,'prerequisite',100,False); state=f.get('state','')
    if state not in ('Not assessed','Learning','Guided practice','Independent (self-reported)'): raise ValueError('Select a valid status.')
    nodes=dict(db.execute('SELECT skill,prerequisite FROM coach_nodes WHERE role_id=?',(i,)))
    if p and p not in nodes: raise ValueError('Add the prerequisite skill first.')
    chain={s}; cur=p
    while cur:
        if cur in chain: raise ValueError('A skill tree cannot contain a cycle.')
        chain.add(cur); cur=nodes.get(cur,'')
    with db: db.execute('INSERT INTO coach_nodes(role_id,skill,prerequisite,state) VALUES(?,?,?,?) ON CONFLICT(role_id,skill) DO UPDATE SET prerequisite=excluded.prerequisite,state=excluded.state',(i,s,p,state))

def delete(db,i):
    role(db,i)
    with db:
        for t in ('coach_events','coach_nodes'): db.execute('DELETE FROM '+t+' WHERE role_id=?',(i,))
        db.execute('DELETE FROM coach_roles WHERE id=?',(i,))

def form_select(name,opts): return '<select name="'+name+'">'+''.join('<option>'+E(v)+'</option>' for v in opts)+'</select>'
def field(n,label,typ='text',val='',req=True): return f'<label>{E(label)}<input name="{n}" type="{typ}" value="{E(val)}" {"required" if req else ""}></label>'
def dash(db,csrf):
    roles=db.execute('SELECT id,title,field,hours,budget,currency FROM coach_roles ORDER BY id').fetchall(); total=sum(r[3] for r in roles)
    counts=Counter(); cards=''
    for i,t,f,h,b,c in roles:
        rows,s,g=report(db,i); counts.update(g.keys()); cards+=f'<div class="panel"><h2><a href="/coach/view?id={i}">{E(t)}</a></h2><p>{E(f)} · {h:g} study hours/week · {E(c)} {b:g} budget</p><p>{len(rows)} journal entries · {len(g)} suggested improvement areas</p></div>'
    shared=', '.join(E(s) for s,n in counts.items() if n>1) or 'No recurring cross-role gaps yet.'
    return f'''<div class="kicker">Career intelligence · multi-role</div><h1>Evolution</h1><p>Thank you for investing in your capabilities. Record successes and obstacles across jobs, studies, freelance work or personal projects. Keep employer secrets and customer data out of the journal.</p><div class="panel"><h2>Across your roles</h2><p>{len(roles)} roles · {total:g} proposed study hours/week (check for overlap with work, sleep and other commitments).</p><p>Shared improvement themes: {shared}</p><p class="muted">Themes are keyword-based hypotheses from your own records, not a psychological assessment.</p></div>{cards}<div class="panel"><h2>Add a role</h2><form action="/coach/add" method="post">{csrf}{field('title','Role or project')}{field('field','Field / custom specialization')}{field('goal','Desired outcome')}{field('hours','Available study hours per week for this role','number','2')}{field('budget','Learning budget for this plan','number','0')}{field('currency','Currency','text','INR')}{field('access','Equipment, software or mentor access',req=False)}<button>Add role</button></form></div><p><a href="/coach/opportunities">Live opportunity search</a> · <a href="/coach/material">Course and video intelligence</a></p>'''

def render(db,i,csrf):
    _,t,f,goal,h,b,c,access=role(db,i); rows,strengths,gaps=report(db,i); cards=''
    for s,n in gaps.most_common():
        _,task,value=RULES.get(s,('', 'Describe a measurable practice task with a success criterion; request feedback from an appropriate mentor.', 'Potentially improve task-specific independence.'))
        cards+=f'<div class="panel"><h2>{E(s.title())}</h2><p>{n} problem mention(s); {strengths[s]} achievement mention(s). A possible improvement area, not a diagnosis.</p><p><strong>Next quest:</strong> {E(task)}</p><p><strong>Potential benefit:</strong> {E(value)}</p><p>Start with a free exercise; reserve {min(h,1):g} hour(s) of your weekly allowance. Reassess before purchasing training.</p></div>'
    nodes=db.execute('SELECT skill,prerequisite,state FROM coach_nodes WHERE role_id=? ORDER BY id',(i,)).fetchall(); states={s:st for s,p,st in nodes}; tree=''
    for s,p,st in nodes:
        ready=not p or states.get(p)=='Independent (self-reported)'; tree+=f'<tr><td>{E(p or "Foundation")} → {E(s)}</td><td>{E(st)}</td><td>{"Ready to explore" if ready else "Review prerequisite"}</td></tr>'
    history=''.join(f'<div class="panel"><small>{E(k)} · {E(date)} UTC</small><pre>{E(d)}</pre><p>Outcome: {E(o or "Not recorded")}</p><form action="/coach/event-delete" method="post">{csrf}<input type="hidden" name="id" value="{i}"><input type="hidden" name="event_id" value="{eid}"><button class="secondary">Delete entry</button></form></div>' for eid,k,d,s,o,date in rows[:50])
    hidden=f'{csrf}<input type="hidden" name="id" value="{i}">'; opt=form_select('kind',['Achievement','Problem','Progress','Independent demonstration']); stat=form_select('state',['Not assessed','Learning','Guided practice','Independent (self-reported)'])
    return f'''<p><a href="/coach">All roles</a></p><h1>{E(t)}</h1><p>{E(f)} · Goal: {E(goal)} · {h:g} hours/week · {E(c)} {b:g} budget</p><p>Access: {E(access or 'Not specified')}</p><div class="panel"><h2>Share an achievement or obstacle</h2><form action="/coach/event" method="post">{hidden}<label>Type{opt}</label><label>What happened? <textarea name="description" maxlength="3000" required></textarea></label>{field('skill','Skill (optional custom tag)',req=False)}<label>Result, evidence or blocker <textarea name="outcome" maxlength="800"></textarea></label><button>Save and reassess</button></form></div><h2>Recognize progress</h2><p>{E(', '.join(s+' ('+str(n)+')' for s,n in strengths.most_common()) or 'Record an achievement to start.')}</p><h2>Suggested improvement quests</h2>{cards or '<p>No problem entries yet.</p>'}<div class="panel scroll"><h2>Dynamic skill evolution tree</h2><p>Nodes emerge from your journal. You can revise prerequisites and self-reported skill states. No automatic mastery award.</p><table><tr><th>Prerequisite → skill</th><th>State</th><th>Next step</th></tr>{tree}</table><form action="/coach/node" method="post">{hidden}{field('skill','Skill name (new or existing)')}{field('prerequisite','Prerequisite skill (optional, exact name)',req=False)}<label>Evidence status{stat}</label><button>Update skill tree</button></form></div><p><a href="/pathways">Plan courses, time and investment</a> · <a href="/quests">Earn skill XP through learning</a></p><h2>Recent journal</h2>{history}<form action="/coach/delete" method="post">{hidden}<label><input type="checkbox" name="confirm" value="1" required> Delete this role and its journal and tree</label><button class="danger">Delete role</button></form>'''
