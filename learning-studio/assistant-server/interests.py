"""Transparent educational interest matching, not aptitude or career prediction."""
import json
import career_detail
import future_routes
from html import escape
E=lambda x:escape(str(x),quote=True)
DOMAINS={
 'law':('Law & justice',('Lawyer','Judge','Legal researcher','Legal compliance specialist'),'case files','a witness statement','a mock case summary','review the original records'),
 'engineering':('Engineering & electronics',('Electronics engineer','Mechanical engineer','Civil engineer','Electrical engineer','Robotics engineer','Aerospace engineer'),'test boards','a sensor measurement','a prototype test report','repeat a controlled measurement'),
 'computing':('Computing & AI',('Software engineer','AI researcher','Cybersecurity analyst','Data scientist','Game developer'),'test cases','a benchmark result','a software test report','reproduce the test with known inputs'),
 'health':('Health & life sciences',('Doctor','Nurse','Pharmacist','Biomedical researcher','Physiotherapist'),'research records','a published research claim','a fictional research summary','compare with a documented reference'),
 'science':('Science & research',('Physicist','Chemist','Biologist','Astronomer','Mathematician'),'experiment records','an experimental result','a laboratory report','repeat the experiment under comparable conditions'),
 'business':('Business & finance',('Entrepreneur','Accountant','Financial analyst','Product manager','Marketing specialist'),'sample orders','a sales estimate','a fictional market report','compare with independently recorded totals'),
 'creative':('Arts, design & media',('Architect','Graphic designer','Writer','Filmmaker','Musician','Animator'),'design sketches','a user preference claim','a design review','compare with feedback from a structured user test'),
 'education':('Education & social impact',('Teacher','Professor','Psychologist','Social worker','Education researcher'),'practice sheets','a learning-outcome claim','a lesson evaluation','compare results on equivalent unseen tasks'),
 'public':('Public service & environment',('Civil servant','Policy analyst','Diplomat','Environmental scientist','Urban planner'),'survey records','a policy outcome claim','a fictional public project report','compare independent records under similar conditions'),
 'practical':('Skilled trades & operations',('Electrician','Technician','Mechanic','Manufacturing specialist','Logistics coordinator','Agriculture specialist'),'inspection records','an equipment performance claim','an inspection report','check against a documented reference'),
}
# Options are activities rather than claims about ability or identity. Each maps to one field.
QUESTIONS=(
 ('activity','Which activity would you choose for an afternoon project?',('Compare evidence in a mock dispute','Build and test a circuit or machine','Create a small app or algorithm','Read a study about how the body works','Design an experiment to test a theory','Plan a small business','Design a poster, story or space','Explain a difficult concept to someone','Plan a community improvement','Repair or inspect a piece of equipment')),
 ('problem','Which kind of problem would you most enjoy investigating?',('Whether an argument is supported by rules and evidence','Why a prototype fails','Why a program produces an incorrect result','What a biological research finding means','Why an observation disagrees with a hypothesis','Why a business is losing customers','Why a design does not communicate its message','Why learners struggle with a topic','Why a public service is not reaching people','Why a machine or process is inefficient')),
 ('output','What would you most like to create?',('A well-supported legal argument','A working physical prototype','A useful software tool','An explanation of a life-science discovery','A reproducible experiment','A product or business plan','An original creative work','A lesson or learning activity','A proposal for public improvement','A reliable repair or operating procedure')),
 ('evidence','Which source material would you voluntarily spend time studying?',('Case studies and legislation','Schematics and engineering manuals','Code and technical documentation','Biology and health research','Scientific papers and datasets','Business reports and market research','Art, design and literature','Learning and social research','Public policy and environmental reports','Equipment manuals and process checklists')),
 ('role','Which role would you like to try on a fictional team project?',('Examine competing arguments fairly','Design and verify the physical system','Build and debug the digital system','Interpret life-science evidence','Investigate a question experimentally','Organize resources and evaluate trade-offs','Communicate ideas through creative design','Teach or support teammates','Consider community impact and policy','Make sure practical operations work reliably')),
 ('future','Which challenge would you choose to explore for a month?',('Analyze a fictional legal issue','Prototype a new electronic or mechanical device','Develop a small intelligent application','Explore a published biological discovery','Investigate a scientific mystery','Test a business idea','Develop a creative portfolio','Develop a better way to teach a concept','Research a public or environmental problem','Improve a repair or production workflow')),
)
KEYS=tuple(DOMAINS)
CAREERS={career:key for key,v in DOMAINS.items() for career in v[1]}
def init(db):
    db.execute('CREATE TABLE IF NOT EXISTS interest_profile(id INTEGER PRIMARY KEY CHECK(id=1), data TEXT NOT NULL)')
def profile(db):
    init(db); row=db.execute('SELECT data FROM interest_profile WHERE id=1').fetchone()
    return json.loads(row[0]) if row else None

def save(db,f):
    if f.get('consent')!='1': raise ValueError('Consent is required.')
    primary=f.get('primary',''); secondary=f.get('secondary','')
    allowed=('', 'Undecided','Other',*CAREERS)
    if primary not in allowed or secondary not in allowed: raise ValueError('Choose valid career options.')
    def note(k):
        s=f.get(k,'').strip()
        if len(s)>600: raise ValueError('Written answers must be at most 600 characters.')
        return s
    answers={}; counts={k:0 for k in KEYS}
    for key,q,opts in QUESTIONS:
        value=f.get('i_'+key,'')
        if value not in ('','skip',*KEYS): raise ValueError('Invalid activity choice.')
        if value in counts: counts[value]+=1
        answers[key]={'choice':value,'extra':note('x_'+key)}
    # Career declaration is separate from activity counts. Only a unique top activity field is inferred.
    top=max(counts.values()); leaders=[k for k in KEYS if counts[k]==top and top>0]
    suggested=leaders[0] if len(leaders)==1 and top>=2 else None
    context=f.get('context','auto')
    if context not in ('auto','neutral',*KEYS): raise ValueError('Invalid practice context.')
    p={'primary':primary,'secondary':secondary,'career_note':note('career_note'),'answers':answers,'counts':counts,'leaders':leaders,'suggested':suggested,'context':context}
    old=profile(db)
    if old and old.get('primary')==primary and old.get('detail'): p['detail']=old['detail']
    with db: db.execute('INSERT OR REPLACE INTO interest_profile VALUES(1,?)',(json.dumps(p),))
    return p

def active(db):
    p=profile(db)
    if not p: return None
    if p['context']=='neutral': return None
    if p['context'] in DOMAINS: return p['context']
    d=p.get("detail",{})
    if d.get("branch_note") and d.get("related"):
        return d["related"] if d["related"] in DOMAINS else None
    return CAREERS.get(p['primary']) or p['suggested']

def select(name,items,current=''):
    return '<select name="'+E(name)+'">'+''.join(f'<option value="{E(k)}"'+(' selected' if k==current else '')+f'>{E(v)}</option>' for k,v in items)+'</select>'

def career_select(name,current):
    s='<select name="'+name+'">'
    for k in ('','Undecided','Other'):
        s+=f'<option value="{E(k)}"'+(' selected' if k==current else '')+f'>{E(k or "Not selected")}</option>'
    for key,v in DOMAINS.items():
        s+=f'<optgroup label="{E(v[0])}">'+''.join(f'<option'+(' selected' if c==current else '')+f'>{E(c)}</option>' for c in v[1])+'</optgroup>'
    return s+'</select>'

def dashboard(db,csrf):
    p=profile(db) or {}; answers=p.get('answers',{})
    result=''
    if p:
        ordered=sorted(KEYS,key=lambda k:-p['counts'][k]); total=sum(p['counts'].values())
        scores=''.join(f'<li>{E(DOMAINS[k][0])}: {p["counts"][k]} of {total} answered activity questions</li>' for k in ordered if p['counts'][k])
        lead=p['suggested']; msg=DOMAINS[lead][0] if lead else 'No clear leading field yet; explore several interests.'
        k=active(db); context=DOMAINS[k][0] if k else 'General reasoning'
        result=f'<section class="panel"><h2>Your interest map</h2><p>Declared career: {E(p["primary"] or "Not selected")} · Also considering: {E(p["secondary"] or "Not selected")}</p><p>Activity pattern: {E(msg)}</p><ul>{scores or "No activity choices recorded."}</ul><p><strong>Practice context:</strong> {E(context)}. You can override this below.</p><p>These are counts of voluntary preferences, not aptitude, IQ or career suitability scores. Different interests can coexist. Written notes are visible below for your review, not automatically classified.</p><a class="btn" href="/cognition">Continue to intelligence lab</a></section>'
    if p:
        result+=career_detail.summary(p.get("detail",{}),CAREERS.get(p.get("primary")))
        if not p.get("detail"): result+='<section class="panel"><h2>Go deeper into your career</h2><p>Specify your branch, current work, skills and goals.</p><a class="btn" href="/interests/detail">Choose specialization</a></section>'
    questions=''
    for i,(key,q,opts) in enumerate(QUESTIONS):
        a=answers.get(key,{})
        pairs=list(zip(KEYS,opts)); pairs=pairs[i:]+pairs[:i]
        questions+=f'<section class="panel"><h2>{E(q)}</h2>{select("i_"+key,[("","Not answered"),*pairs,("skip","Other / unsure / prefer not to answer")],a.get("choice",""))}<label>Why? Or give your own option (optional)</label><textarea name="x_{key}" maxlength="600">{E(a.get("extra",""))}</textarea></section>'
    return f'<h1>Interests & career exploration</h1><p>Choose what genuinely interests you, not what you think is correct. All questions are optional; you can change your answers or delete them. Avoid sensitive or identifying details.</p>{result}<form method="post" action="/interests">{csrf}<section class="panel"><h2>Career interests</h2><label>First career you are curious about</label>{career_select("primary",p.get("primary",""))}<label>Another career you are curious about</label>{career_select("secondary",p.get("secondary",""))}<label>Other interests, aspirations or reasons (optional)</label><textarea name="career_note" maxlength="600">{E(p.get("career_note",""))}</textarea></section>{questions}<section class="panel"><label>Choose learning context</label>{select("context",[("auto","Automatic (declared career first, then clear activity pattern)"),("neutral","General reasoning"),*((k,v[0]) for k,v in DOMAINS.items())],p.get("context","auto"))}<label><input type="checkbox" name="consent" value="1" required> Store these preferences for my personal learning.</label><button>Analyse and save interests</button></section></form>'+ (f'<form method="post" action="/interests/delete">{csrf}<button class="danger">Delete interest profile</button></form>' if p else '')

def contextualize(t,domain):
    if domain not in DOMAINS: return t
    _,_,objects,claim,report,check=DOMAINS[domain]
    k,*_=t
    if k=='logic': q=f'In a fictional project, all reviewed {objects} have a reference number. Record X is one of the reviewed {objects}. What follows?'; opts=('Record X has a reference number','Only record X has a reference number','All unreviewed records have a reference number'); ans=0
    elif k=='numeracy': q=f'You review 4 {objects} per hour for 3 hours at a constant rate. How many do you review?'; opts=('7','12','16'); ans=1
    elif k=='evidence': q=f'You are checking {claim}. Which action best tests its reliability?'; opts=(check.capitalize(),'Accept the claim because it is recent','Reject the claim without checking'); ans=0
    else: q=f'You find an inconsistency in {report}. What is a useful first step?'; opts=('Locate the specific discrepancy and check the source','Discard all work immediately','Ignore the inconsistency'); ans=0
    return (*t[:5],q,opts,ans)


def save_detail(db,f):
    p=profile(db)
    d=career_detail.save(p,f,CAREERS)
    p['detail']=d
    with db: db.execute('UPDATE interest_profile SET data=? WHERE id=1',(json.dumps(p),))
    return d

def current_detail(db):
    p=profile(db) or {}
    d=p.get('detail',{})
    expected=d.get('related') if d.get('branch_note') and d.get('related') else CAREERS.get(p.get('primary'))
    return d if d.get('career')==p.get('primary') and expected==active(db) and active(db) else {}

def practice_context(db):
    import hashlib
    domain=active(db)
    d=current_detail(db)
    return (domain or '')+(':'+hashlib.sha256(json.dumps(d,sort_keys=True).encode()).hexdigest()[:16] if d else '')

def practice_task(db,t):
    t=contextualize(t,active(db))
    d=current_detail(db)
    if not d: return t
    branch=future_routes.branch_name(d)
    work=d.get('work','')
    # Use explicit selections only; never interpolate private free-text into a question.
    prefix=' · '.join(x for x in (future_routes.branch_name(d),work) if x and x!=career_detail.OTHER)
    if not prefix: return t
    special={
        'Embedded systems':('firmware test cases','a timing measurement','a firmware test report','repeat the test with known inputs'),
        'VLSI / semiconductor design':('simulation test cases','a timing simulation result','a verification report','rerun the simulation with documented inputs'),
        'PCB and hardware design':('PCB inspection records','a prototype measurement','a board test report','compare with a known reference under the same conditions'),
        'IoT and sensor systems':('sensor test records','a sensor reading','a sensor integration report','compare against a known reference under the same conditions'),
        'Corporate law':('contract review records','a contractual claim in a fictional case','a contract review summary','review the original contract and supporting evidence'),
        'Criminal law':('fictional evidence records','a claim in a fictional case','a mock evidence summary','compare with independently documented evidence'),
    }
    if branch in special:
        objects,claim,report,check=special[branch]
        k=t[0]
        if k=='logic': q=f'All approved {objects} contain a reference ID. Record X is an approved record in this set. What follows?'; opts=('X contains a reference ID','Only X contains an ID','All unapproved records contain an ID'); ans=0
        elif k=='numeracy': q=f'You review 4 {objects} per hour for 3 hours at a constant rate. How many are reviewed?'; opts=('7','12','16'); ans=1
        elif k=='evidence': q=f'You are evaluating {claim}. Which action best checks reliability?'; opts=(check.capitalize(),'Accept the claim because it is recent','Reject it without checking'); ans=0
        else: q=f'You find an inconsistency in {report}. What is a useful first step?'; opts=('Locate the discrepancy and check the source','Discard all work immediately','Ignore the inconsistency'); ans=0
        t=(*t[:5],q,opts,ans)
    return (*t[:5],f'Practice context: {prefix}. {t[5]}',t[6],t[7])
