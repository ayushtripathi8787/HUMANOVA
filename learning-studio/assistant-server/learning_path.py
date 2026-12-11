"""Course decision, skill investment and time planning. Transparent estimates, no mastery guarantee."""
import json, math, html
from collections import defaultdict
E=lambda x:html.escape(str(x),quote=True)
SLOTS={'morning':'Morning','afternoon':'Afternoon','evening':'Evening','commute':'Commute / safe passenger travel','weekend':'Weekend focused time'}
# Topic groups are suggestions, not accredited curricula or a complete map of any profession.
PATHS={
 'Embedded systems': [('C programming',12),('Digital logic and electronics',10),('Microcontroller GPIO and timers',16),('Interrupts and serial protocols',18),('Debugging and RTOS',24),('Independent firmware project',24)],
 'PCB design': [('Circuit fundamentals',12),('Schematic and component selection',12),('PCB layout and design rules',18),('Manufacturing files and assembly',12),('Testing and board revision',20)],
 'Digital electronics': [('Number systems and Boolean logic',10),('Combinational circuits',14),('Sequential circuits',16),('Timing and state machines',16),('Independent design and verification',20)],
 'VLSI': [('Digital logic',12),('HDL and RTL design',20),('Functional verification',24),('Timing and synthesis',24),('Independent RTL project',24)],
 'Software development': [('Programming fundamentals',20),('Data structures and algorithms',20),('Version control and testing',16),('Application design and APIs',24),('Independent software project',24)],
 'Law / legal research': [('Legal system and source hierarchy',12),('Case and statute research',18),('Evidence and argument analysis',18),('Legal writing and citation',18),('Fictional case research project',20)],
 'Custom field': []}

def init(db):
    db.executescript('''CREATE TABLE IF NOT EXISTS learning_plans(id INTEGER PRIMARY KEY AUTOINCREMENT, data TEXT NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS learning_sessions(id INTEGER PRIMARY KEY AUTOINCREMENT, plan_id INTEGER NOT NULL, slot TEXT NOT NULL, minutes INTEGER NOT NULL, score INTEGER NOT NULL, task TEXT NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP);''')

def number(f,k,lo,hi,integer=False):
    try: x=float(f.get(k,''))
    except (ValueError,TypeError): raise ValueError('Enter a numeric value for '+k.replace('_',' ')+'.')
    if not math.isfinite(x) or not lo<=x<=hi or (integer and x!=int(x)): raise ValueError('Check range for '+k.replace('_',' ')+'.')
    return int(x) if integer else x

def text(f,k,n,required=True):
    v=f.get(k,'').strip()
    if len(v)>n or (required and not v): raise ValueError('Check '+k.replace('_',' ')+'.')
    return v

def lines(raw): return list(dict.fromkeys(x.strip() for x in raw.splitlines() if x.strip()))
def key(x): return ' '.join(x.casefold().split())
def validate(f):
    d={k:text(f,k,n,required) for k,n,required in [('course',150,True),('goal',200,True),('syllabus',2500,False),('known',2500,False),('custom_topics',2500,False),('constraints',600,False),('currency',8,True)]}
    d['field']=f.get('field',''); d['status']=f.get('status',''); d['access']=f.get('access',''); d['preferred']=f.get('preferred','')
    if d['field'] not in PATHS or d['status'] not in ('Considering','In progress','Finished') or d['access'] not in ('No practical access','Simulation / computer','Equipment / supervised access') or d['preferred'] not in SLOTS: raise ValueError('Choose valid planning options.')
    for k,lo,hi,integer in [('video_hours',0,5000,False),('watched_hours',0,5000,False),('speed',.5,3,False),('practice_hours',0,5000,False),('review_hours',0,5000,False),('weeks',1,520,True),('budget',0,100000000,False),('course_cost',0,100000000,False),('extra_cost',0,100000000,False),('custom_hours',1,1000,False)]: d[k]=number(f,k,lo,hi,integer)
    if d['watched_hours']>d['video_hours']: raise ValueError('Watched content cannot exceed total course content hours.')
    d['slots']={k:number(f,'slot_'+k,0,40) for k in SLOTS}
    if sum(d['slots'].values())>60: raise ValueError('Use a sustainable weekly study budget of at most 60 hours; do not count overlapping slots.')
    if d['field']=='Custom field' and not lines(d['custom_topics']): raise ValueError('For a custom field, enter your target competencies, one per line.')
    return d

def save(db,f):
    d=validate(f)
    with db: return db.execute('INSERT INTO learning_plans(data) VALUES (?)',(json.dumps(d),)).lastrowid

def get(db,i):
    row=db.execute('SELECT data FROM learning_plans WHERE id=?',(i,)).fetchone()
    if not row: raise ValueError('Plan not found.')
    return json.loads(row[0])

def analyse(d):
    targets=list(PATHS[d['field']]); existing={key(t) for t,_ in targets}
    for t in lines(d['custom_topics']):
        if key(t) not in existing: targets.append((t,d['custom_hours'])); existing.add(key(t))
    covered={key(t) for t in lines(d['syllabus'])}; known={key(t) for t in lines(d['known'])}
    remaining=[(t,h,'Already demonstrated (self-reported)' if key(t) in known else 'Covered by selected course' if key(t) in covered else 'Additional learning / practice needed') for t,h in targets]
    gaps=[(t,h) for t,h,s in remaining if s.startswith('Additional')]; relevant=sum(s=='Covered by selected course' for _,_,s in remaining)
    watching=max(0,d['video_hours']-d['watched_hours'])/d['speed']; focused=d['practice_hours']+d['review_hours']+sum(h for _,h in gaps)
    total=watching+focused; capacity=sum(d['slots'].values()); focus_capacity=capacity-d['slots']['commute']; commute=min(watching,d['slots']['commute']*d['weeks'])
    # Course exposure can use commute; projects, testing and recall need focused time.
    duration=max(math.ceil(total/capacity) if capacity else (math.inf if total else 0),math.ceil(focused/focus_capacity) if focus_capacity else (math.inf if focused else 0))
    cost=d['course_cost']+d['extra_cost']; feasible=duration<=d['weeks']; affordable=cost<=d['budget']
    if not lines(d['syllabus']): advice='Inspect the syllabus before deciding; course fit is unknown.'
    elif not relevant and gaps: advice='Compare alternatives: no exact overlap with the remaining target topics was found. Review topic wording manually before switching.'
    elif not affordable: advice='Defer paid purchases or use a free alternative; the proposed cost exceeds your budget.'
    elif not feasible: advice='Adjust the deadline or reduce scope; the present schedule does not fit.'
    elif not gaps: advice='Continue or finish the selected course if it suits your goals; prioritize independent practice rather than more courses.'
    else: advice='Continue or consider the course for matching topics, then fill the listed gaps with targeted modules or projects.'
    return dict(targets=remaining,gaps=gaps,relevant=relevant,watching=watching,focused=focused,total=total,capacity=capacity,focus_capacity=focus_capacity,duration=duration,cost=cost,feasible=feasible,affordable=affordable,advice=advice)

def log(db,i,f):
    get(db,i); slot=f.get('slot',''); task=f.get('task','')
    if slot not in SLOTS or task not in ('Recall','Application'): raise ValueError('Choose valid session details.')
    minutes=number(f,'minutes',5,180,True); score=number(f,'score',0,100,True)
    with db: db.execute('INSERT INTO learning_sessions(plan_id,slot,minutes,score,task) VALUES(?,?,?,?,?)',(i,slot,minutes,score,task))

def slot_report(db,i,d):
    rows=db.execute('SELECT slot,minutes,score,task FROM learning_sessions WHERE plan_id=?',(i,)).fetchall(); result=[]
    for slot in SLOTS:
        # Compare same task category only, never pool recall with applications.
        for task in ('Recall','Application'):
            vals=[(m,s) for k,m,s,t in rows if k==slot and t==task]
            if vals: result.append((slot,task,len(vals),sum(s for _,s in vals)/len(vals),sum(m for m,_ in vals)))
    candidates=[r for r in result if r[1]=='Recall' and r[2]>=3 and d['slots'][r[0]]>0 and r[0]!='commute']
    return result, (max(candidates,key=lambda r:r[3])[0] if len(candidates)>=2 else None)

def delete(db,i,f):
    if f.get('confirm')!='1': raise ValueError('Confirm deletion.')
    with db:
        db.execute('DELETE FROM learning_sessions WHERE plan_id=?',(i,)); db.execute('DELETE FROM learning_plans WHERE id=?',(i,))

def form(csrf,d=None):
    d=d or {}; val=lambda k,default='':E(d.get(k,default))
    def select(k,opts): return '<select name="'+k+'">'+''.join(f'<option value="{E(v)}"'+(' selected' if d.get(k)==v else '')+f'>{E(t)}</option>' for v,t in (opts.items() if isinstance(opts,dict) else ((v,v) for v in opts)))+'</select>'
    def inp(k,label,default,lo,hi,step='any'): return f'<label>{E(label)}<input type="number" name="{k}" required min="{lo}" max="{hi}" step="{step}" value="{val(k,default)}"></label>'
    def area(k,label): return f'<label>{E(label)}<textarea name="{k}" maxlength="2500">{val(k)}</textarea></label>'
    catalog=''.join(f'<details><summary>{E(k)} target topics</summary><p>{E("; ".join(t for t,_ in ts))}</p></details>' for k,ts in PATHS.items() if ts)
    return f'''<div class="panel"><h2>Plan a learning route</h2><p>Thank you for taking your development seriously. Start with what fits your life, not what costs the most. All inputs are estimates; no course guarantees mastery or earnings.</p><form method="post" action="/pathways/save">{csrf}<label>Course or playlist<input required name="course" maxlength="150" value="{val('course')}"></label><label>Goal / independent task<input required name="goal" maxlength="200" value="{val('goal')}"></label><label>Target field{select('field',PATHS.keys())}</label>{catalog}<label>Course status{select('status',('Considering','In progress','Finished'))}</label>{area('syllabus','Course syllabus: one target topic per line (exact match to suggested topic names; edit or review manually)')}{area('known','Topics already demonstrated independently (self-reported; one exact topic per line)')}{area('custom_topics','Additional or custom target competencies (one per line)')}{inp('custom_hours','Estimated study/practice hours per custom competency',10,1,1000)}<label>Practical access{select('access',('No practical access','Simulation / computer','Equipment / supervised access'))}</label><div class="grid">{inp('video_hours','Total course content hours at 1x',20,0,5000)}{inp('watched_hours','Content hours already covered at 1x',0,0,5000)}{inp('speed','Playback speed',1,0.5,3)}{inp('practice_hours','Remaining practice hours for current course',15,0,5000)}{inp('review_hours','Remaining recall / review hours',5,0,5000)}{inp('weeks','Target weeks',12,1,520,'1')}</div><h2>Weekly time available</h2><p>Enter non-overlapping hours after work, sleep, family and rest. Commute is for safe passenger study only, not lab work or driving.</p><div class="grid">{''.join(f'<label>{E(v)} hours/week<input type="number" name="slot_{k}" min="0" max="40" step="0.25" value="{E(d.get("slots",{}).get(k,0))}" required></label>' for k,v in SLOTS.items())}</div><label>Preferred focused time{select('preferred',SLOTS)}</label><h2>Skill investment</h2><label>Currency (e.g. INR)<input name="currency" required maxlength="8" value="{val('currency','INR')}"></label><div class="grid">{inp('budget','Total affordable remaining budget',0,0,100000000)}{inp('course_cost','Remaining course fees (exclude sunk cost)',0,0,100000000)}{inp('extra_cost','Estimated extra courses, equipment, exams and tools',0,0,100000000)}</div><label>Other constraints, deadlines or commitments<textarea name="constraints" maxlength="600">{val('constraints')}</textarea></label><button>Generate and save route</button></form></div>'''

def dashboard(db,csrf):
    rows=db.execute('SELECT id,data,created FROM learning_plans ORDER BY id DESC').fetchall()
    cards=''.join(f'<div class="panel"><a href="/pathways/view?id={i}">{E(json.loads(raw)["course"])}</a><p>{E(json.loads(raw)["goal"])} · {E(created)} UTC</p></div>' for i,raw,created in rows)
    return '<div class="kicker">Growth / course intelligence</div><h1>Your learning path</h1><p>Compare learning investments, skill gaps and time constraints. A course is a resource, not a qualification.</p>'+cards+form(csrf)

def render(db,i,csrf):
    d=get(db,i); a=analyse(d); result,best=slot_report(db,i,d)
    course_rows=db.execute("SELECT COUNT(*), SUM(CASE WHEN EXISTS(SELECT 1 FROM quest_events e WHERE e.lesson_id=l.id AND e.stage='exposure') THEN 1 ELSE 0 END), SUM(CASE WHEN EXISTS(SELECT 1 FROM quest_events e WHERE e.lesson_id=l.id AND e.stage='application') THEN 1 ELSE 0 END) FROM quest_lessons l WHERE lower(l.course)=lower(?)",(d['course'],)).fetchone()
    quest_summary=f"{course_rows[0]} registered lessons; {course_rows[1] or 0} explored; {course_rows[2] or 0} with checked application answers. Not entire-course coverage or mastery."
    prior=[]
    for pid,raw,created in db.execute('SELECT id,data,created FROM learning_plans WHERE id<? ORDER BY id DESC',(i,)):
        old=json.loads(raw)
        if key(old['course'])==key(d['course']) and key(old['goal'])==key(d['goal']):
            old_a=analyse(old); prior.append(f'<p>Earlier plan <a href="/pathways/view?id={pid}">#{pid}</a> ({E(created)} UTC): {old_a["total"]:.1f} h estimated, {len(old_a["gaps"])} gap groups, {E(old["currency"])} {old_a["cost"]:,.2f} estimated remaining spend. Changes may reflect revised estimates, not verified growth.</p>'); break
    duration='Not feasible with current available time' if math.isinf(a['duration']) else f'{a["duration"]} weeks (estimated minimum)'
    preferred=best or (d['preferred'] if d['preferred']!='commute' and d['slots'][d['preferred']]>0 else max((k for k in SLOTS if k!='commute'),key=lambda k:d['slots'][k]))
    timing=SLOTS[preferred] if a['focus_capacity'] else 'No focused time available'
    if best: timing+=' — provisional highest mean delayed recall among logged comparable categories; not a causal finding.'
    else: timing+=' — initial preference/availability, not measured optimum.'
    flow=[('Starting point',d['status']+' · '+d['field']),('Course choice',a['advice']),('Remaining gaps',str(len(a['gaps']))+' topic groups, not necessarily separate courses'),('Time and investment',duration+' · '+d['currency']+' '+format(a['cost'],',.2f')),('Independent evidence','Complete a new task without assistance, then retest after a delay.'),('Potential long return','Portfolio and transferable skills; employment, income or product opportunities depend on demand, qualifications and performance.')]
    flow_html=''.join(f'<div class="panel" style="text-align:center;margin:6px 0"><div class="kicker">{E(t)}</div><p>{E(v)}</p></div>'+('<p style="text-align:center;margin:0">↓</p>' if j<len(flow)-1 else '') for j,(t,v) in enumerate(flow))
    topics=''.join(f'<tr><td>{E(t)}</td><td>{E(s)}</td><td>{h:g} h if gap</td></tr>' for t,h,s in a['targets'])
    history=''.join(f'<tr><td>{E(SLOTS[k])}</td><td>{E(t)}</td><td>{n}</td><td>{s:.1f}%</td><td>{m} min</td></tr>' for k,t,n,s,m in result)
    # Suggested weekly split respects the available slots and separates focused work from exposure.
    if not math.isinf(a['duration']) and a['duration']>0:
        weekly_video=a['watching']/a['duration']; commute=min(weekly_video,d['slots']['commute']); remaining=weekly_video-commute+a['focused']/a['duration']; allocation=[]
        for k in [preferred]+[x for x in SLOTS if x not in (preferred,'commute')]:
            h=min(remaining,d['slots'][k]); remaining-=h; allocation.append((SLOTS[k],h))
        schedule=f'<p>Passenger commute exposure: {commute:.2f} h/week. Focused slots (course, practice, review): '+E(', '.join(f'{k}: {v:.2f} h' for k,v in allocation if v>0) or 'None')+'. Spread sessions across days, and leave rest time.</p>'
    else: schedule='<p>Adjust availability or target scope to obtain a feasible weekly schedule.</p>'
    access='Use simulation or supervised access before hands-on work; independent practical mastery cannot be established without suitable resources.' if d['access']!='Equipment / supervised access' else 'Use authorized equipment and appropriate supervision; document results.'
    return f'''<a href="/pathways">← Learning paths</a><h1>{E(d['course'])}</h1><p>Goal: {E(d['goal'])}</p>{flow_html}<div class="panel"><h2>Growth through your choices</h2><p>{E(quest_summary)}</p>{''.join(prior) or '<p>No earlier matching plan saved. Save a revision after reviewing your progress.</p>'}</div><div class="grid"><div class="panel"><h2>Time</h2><p>{a['watching']:.1f} h remaining content at selected speed + {a['focused']:.1f} h focused practice/review/gap work = {a['total']:.1f} h</p><p>{E(duration)} · {'Fits target' if a['feasible'] else 'Does not fit target'} of {d['weeks']} weeks.</p></div><div class="panel"><h2>Money</h2><p>{E(d['currency'])} {a['cost']:,.2f} remaining estimated spend vs {d['budget']:,.2f} budget.</p><p>{'Within stated budget' if a['affordable'] else 'Over budget: defer or find lower-cost options.'}</p><small>No salary forecast or guaranteed return.</small></div></div><div class="panel"><h2>Skill gap map</h2><p>{len(a['gaps'])} additional topic groups. One course may cover several; free practice may replace extra courses. Exact topic matching only, not semantic syllabus analysis.</p><div class="scroll"><table><tr><th>Competency</th><th>Coverage</th><th>Planning estimate</th></tr>{topics}</table></div><p>{E(access)}</p><p>Constraints (self-reported, review manually): {E(d['constraints'] or 'None entered')}</p></div><div class="panel"><h2>Alternative routes</h2><p><b>Low-cost:</b> use free targeted modules and existing resources, confirm costs before paying.</p><p><b>Balanced:</b> complete relevant material and reserve practice hours, then address gaps in order.</p><p><b>Depth-first:</b> prioritize prerequisite gaps and independent projects; extend the deadline rather than adding unnecessary courses.</p><p>1 year: foundational skill and documented projects; 3 years: possible stronger professional portfolio; 5 years: potential specialization or product development. These are scenarios, not forecasts.</p></div><div class="panel"><h2>Study-time recommendation</h2><p>{E(timing)}</p>{schedule}<p>For a starting routine, try short focused sessions, followed by retrieval practice; revisit material on later days. Compare similar delayed recall tasks at different times, with similar difficulty and duration.</p><p><a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC5780548/" rel="noreferrer">Evidence: Teaching the science of learning</a> · spacing and retrieval, not a universal best clock time.</p></div><div class="panel"><h2>Log a study session</h2><p>Enter a self-reported percentage from a comparable delayed recall or application test. Keep conditions similar. Three sessions in each of two focused time slots are a minimum for a tentative comparison, not proof.</p><form action="/pathways/log" method="post">{csrf}<input type="hidden" name="id" value="{i}"><label>Time slot<select name="slot">{''.join(f'<option value="{k}">{E(v)}</option>' for k,v in SLOTS.items())}</select></label><label>Task<select name="task"><option>Recall</option><option>Application</option></select></label><label>Minutes<input type="number" name="minutes" min="5" max="180" required></label><label>Score % (self-reported)<input type="number" name="score" min="0" max="100" required></label><button>Record session</button></form><div class="scroll"><table><tr><th>Slot</th><th>Task</th><th>Sessions</th><th>Mean score</th><th>Minutes</th></tr>{history}</table></div></div><details><summary>Revise choices (save a new plan)</summary>{form(csrf,d)}</details><form method="post" action="/pathways/delete">{csrf}<input type="hidden" name="id" value="{i}"><label><input type="checkbox" name="confirm" value="1" required> Delete this plan and its study sessions</label><br><button class="danger">Delete plan</button></form>'''
