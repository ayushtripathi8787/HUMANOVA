"""Educational learner model, not a psychological or IQ test."""
import json
import interests
import career_detail
from html import escape
E=lambda x: escape(str(x),quote=True)
VERSION='pilot-1'
SURVEY=(
('approach','When you face an unfamiliar problem, what do you usually do?',('Break it into smaller parts','Look for an example','Try possible solutions','Ask for help','Other / unsure')),
('evidence','When two explanations disagree, what do you usually do?',('Compare the evidence','Trust a familiar source','Try both explanations','Ask someone else','Other / unsure')),
('mistakes','What do you usually do after making a mistake?',('Find the cause','Try again immediately','Ask for a hint','Pause and return later','Other / unsure')),
('recall','How do you usually check that you remember something?',('Explain without notes','Reread notes','Solve a new problem','Wait until I need it','Other / unsure')),
('confidence','How do you usually decide how confident you are?',('Check my reasoning','Rely on familiarity','Compare with examples','Ask for feedback','Other / unsure')),
('goal','Which ability would you most like to develop?',('Logical reasoning','Numerical reasoning','Evidence evaluation','Learning and memory','Other / unsure')),
)
TASKS=(
('logic','All copper objects in a box conduct electricity. Object X is in the box and is copper. What follows?',('X conducts electricity','X is the only conductor','Nothing follows'),0,'Apply a stated rule only when all its conditions hold.','Every red card in a deck has a symbol. Card Y is red and in the deck. What follows?',('Y has a symbol','Y is the only red card','All cards are red'),0),
('numeracy','A device uses 2 units of energy each hour for 3 hours. How many units?',('5','6','9'),1,'For a constant rate, multiply rate by duration.','A pump moves 4 litres per minute for 3 minutes. How many litres?',('7','12','16'),1),
('evidence','A sensor sometimes gives incorrect readings. What is the strongest next check?',('Trust the latest reading','Compare it with a known reference under the same conditions','Assume all readings are wrong'),1,'Compare a claim with independent evidence under comparable conditions.','A scale may be inaccurate. Which test is most useful?',('Weigh a known reference mass','Use it once more without a reference','Ask whether it looks new'),0),
('planning','A lamp does not work. What is a useful first diagnostic action?',('Replace every part','Check whether power is present safely','Assume the lamp is broken'),1,'Break a problem into small, safe checks that eliminate possible causes.','A battery-operated toy stops. What is a useful first action?',('Check battery charge and contacts safely','Replace the whole toy','Disassemble every component'),0),
)

def init(db):
    db.executescript('''CREATE TABLE IF NOT EXISTS learner_profiles(id INTEGER PRIMARY KEY CHECK(id=1), version TEXT NOT NULL, survey TEXT NOT NULL, evidence TEXT NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP); CREATE TABLE IF NOT EXISTS learner_practice(id INTEGER PRIMARY KEY, skill TEXT NOT NULL, correct INTEGER NOT NULL, explanation TEXT NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP);''')

def choices(name, options):
    return '<select name="'+E(name)+'" required><option value="">Choose an option</option>'+''.join(f'<option value="{i}">{E(v)}</option>' for i,v in enumerate(options))+'</select>'

def assessment(csrf):
    survey=''.join(f'<section class="panel"><h2>{E(q)}</h2>{choices("s_"+key,opts)}<label>Extra answer (optional)</label><textarea name="x_{key}" maxlength="600" placeholder="Describe your approach in your own words. Avoid identifying or sensitive details."></textarea></section>' for key,q,opts in SURVEY)
    tasks=''.join(f'<section class="panel"><h2>{E(q)}</h2>{choices("a_"+key,opts)}<label>Explain your reasoning (optional)</label><textarea name="r_{key}" maxlength="600"></textarea><label>Confidence</label>{choices("c_"+key,("Unsure","Somewhat sure","Very sure"))}</section>' for key,q,opts,*_ in TASKS)
    return f'<h1>Human DNA</h1><p>This voluntary educational pilot is not an IQ test or mental-health assessment. Your answers stay in this private workspace and can be deleted. Do not enter sensitive information. Written answers are retained for your own review, not automatically scored or shared for model training.</p><form method="post" action="/cognition">{csrf}<label><input type="checkbox" name="consent" value="1" required> I agree to store my responses for personalized educational practice.</label><h2>Learning habits</h2>{survey}<h2>Reasoning sample</h2>{tasks}<button>Build my learning profile</button></form>'

def index(f,k,n):
    v=f.get(k,'')
    if v not in tuple(map(str,range(n))): raise ValueError('Choose a valid option for each question.')
    return int(v)

def optional(f,k):
    v=f.get(k,'').strip()
    if len(v)>600: raise ValueError('Extra answers must be at most 600 characters.')
    return v

def save(db,f):
    if f.get('consent')!='1': raise ValueError('Consent is required.')
    survey={k:{'option':opts[index(f,'s_'+k,len(opts))],'extra':optional(f,'x_'+k)} for k,q,opts in SURVEY}
    evidence={k:{'correct':index(f,'a_'+k,len(opts))==ans,'answer':opts[index(f,'a_'+k,len(opts))],'reasoning':optional(f,'r_'+k),'confidence':index(f,'c_'+k,3)} for k,q,opts,ans,*_ in TASKS}
    with db:
        db.execute('DELETE FROM learner_practice')
        db.execute('INSERT OR REPLACE INTO learner_profiles(id,version,survey,evidence) VALUES(1,?,?,?)',(VERSION,json.dumps(survey),json.dumps(evidence)))

def profile(db):
    row=db.execute('SELECT survey,evidence FROM learner_profiles WHERE id=1').fetchone()
    return tuple(map(json.loads,row)) if row else None

def next_task(db,evidence):
    tried={k for k, in db.execute('SELECT DISTINCT skill FROM learner_practice')}
    goal=career_detail.goal_key(interests.current_detail(db))
    return next((t for t in sorted(TASKS,key=lambda t:(evidence[t[0]]['correct'],t[0]!=goal)) if t[0] not in tried),None)

def dashboard(db,csrf):
    p=profile(db)
    if not p: return '<p><a href="/interests">Optional: set your career and learning interests first</a></p>'+assessment(csrf)
    survey,evidence=p
    habits=''.join(f'<p><strong>{E(q)}</strong><br>{E(survey[k]["option"])}<br>{E(survey[k]["extra"])}</p>' for k,q,_ in SURVEY)
    observed=''.join(f'<p><strong>{E(k.title())}</strong>: {"Correct on this sample" if v["correct"] else "Practice suggested"}<br>Reasoning note: {E(v["reasoning"])}</p>' for k,v in evidence.items())
    t=next_task(db,evidence)
    lesson=''
    if t:
        domain=interests.practice_context(db)
        t=interests.practice_task(db,t)
        k,_,_,_,principle,q,opts,_=t
        lesson=f'<section class="panel"><h2>Next practice: {E(k.title())}</h2><p>{E(principle)}</p><form method="post" action="/cognition/practice">{csrf}<input type="hidden" name="skill" value="{E(k)}"><input type="hidden" name="context" value="{E(domain or '')}"><p>{E(q)}</p>{choices("answer",opts)}<label>Explain your answer (optional)</label><textarea name="explanation" maxlength="600"></textarea><button>Check my answer</button></form></section>'
    else: lesson='<section class="panel"><h2>Pilot practice complete</h2><p>These few tasks cannot establish mastery. A new, unseen assessment after a delay is needed.</p></section>'
    history=''.join(f'<p>{E(k.title())}: {"Correct" if ok else "Review needed"}</p>' for k,ok in db.execute('SELECT skill,correct FROM learner_practice ORDER BY id'))
    return f'<h1>Human DNA</h1><p><a href="/interests">Explore or change career interests and practice context</a></p><p>Preliminary educational observations only. No IQ, personality, or diagnostic labels. Priority is based on sample answers, not on self-reported traits.</p><section class="panel"><h2>Your preferences (self-reported)</h2>{habits}</section><section class="panel"><h2>Observed reasoning</h2>{observed}</section>{lesson}<section class="panel"><h2>Practice history</h2>{history or "No practice yet."}</section><form method="post" action="/cognition/delete">{csrf}<button class="danger">Delete profile and practice records</button></form>'

def practice(db,f):
    p=profile(db)
    if not p: raise ValueError('Create your learning profile first.')
    t=next_task(db,p[1])
    if not t or f.get('skill')!=t[0]: raise ValueError('Open your current learning exercise.')
    domain=interests.practice_context(db)
    if f.get('context','')!=(domain or ''): raise ValueError('Your practice context changed. Reopen the current exercise.')
    t=interests.practice_task(db,t)
    ok=index(f,'answer',len(t[6]))==t[7]
    explanation=optional(f,'explanation')
    with db: db.execute('INSERT INTO learner_practice(skill,correct,explanation) VALUES(?,?,?)',(t[0],int(ok),explanation))
    return ok,t[4],t[6][t[7]]
