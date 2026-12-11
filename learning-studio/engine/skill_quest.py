"""Evidence-labelled skill quests. No remote fetching or AI scoring."""
import html, re, hashlib, sqlite3, json
from urllib.parse import urlsplit, urlencode
from collections import Counter

E=lambda s:html.escape(str(s),quote=True)
STOP=set('about after again also because before being between could during every first from have into more most other should some such than that their them then there these they thing this those through under using very were what when where which while will with would your'.split())
# Each tuple: topic keywords, recall prompt, accepted, transfer prompt, accepted, explanation.
BANK=(
 ('digital logic','What is the output of AND when both inputs are 1?',('1',),'What is the output of NAND when both inputs are 1?',('0',),'NAND inverts AND.'),
 ('ohm law','At 6 V across 1000 ohms, what is the current in mA?',('6','6 ma','6ma'),'Two 1000-ohm resistors in series have 6 V across both. Current in mA?',('3','3 ma','3ma'),'Series resistance adds; I = V/R.'),
 ('gpio','Configure a GPIO to read a button: input or output?',('input',),'To drive an LED with GPIO, configure input or output?',('output',),'Input senses; output drives.'),
 ('binary','Convert decimal 13 to binary.',('1101',),'Convert binary 10110 to decimal.',('22',),'Use powers of two to convert between bases.'),
 ('frequency','A signal repeats every 0.1 seconds. Frequency in Hz?',('10','10 hz','10hz'),'A signal repeats every 0.025 seconds. Frequency in Hz?',('40','40 hz','40hz'),'Frequency is the reciprocal of period.'),
)

VALUE={
 'digital logic': 'Design and debug digital circuits, controller logic and basic hardware systems.',
 'ohm law': 'Estimate circuit currents, choose components and check elementary circuit calculations.',
 'gpio': 'Connect switches, indicators and digital peripherals to microcontrollers safely with appropriate hardware design.',
 'binary': 'Interpret digital registers, bit patterns and low-level data representations.',
 'frequency': 'Interpret timing specifications and reason about periodic signals.'
}

def init(db):
    db.executescript('''CREATE TABLE IF NOT EXISTS quest_lessons(id INTEGER PRIMARY KEY AUTOINCREMENT, course TEXT NOT NULL, title TEXT NOT NULL, skill TEXT NOT NULL, kind TEXT NOT NULL, source TEXT NOT NULL, content TEXT NOT NULL, digest TEXT NOT NULL UNIQUE, created TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS quest_events(id INTEGER PRIMARY KEY, lesson_id INTEGER NOT NULL, skill TEXT NOT NULL, stage TEXT NOT NULL, xp INTEGER NOT NULL, evidence TEXT NOT NULL, detail TEXT NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE(lesson_id,stage));
    CREATE TABLE IF NOT EXISTS quest_attempts(id INTEGER PRIMARY KEY, lesson_id INTEGER NOT NULL, stage TEXT NOT NULL, correct INTEGER NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP);''')

def tidy(s,maxlen,required=True):
    s=s.strip()
    if len(s)>maxlen or (required and not s): raise ValueError('Complete the fields within their length limits.')
    return s

def normalize(s): return ' '.join(re.findall(r'\w+',s.casefold()))

def add(db,f):
    course=tidy(f.get('course',''),150); title=tidy(f.get('title',''),150)
    skill=tidy(f.get('skill',''),100); kind=f.get('kind','')
    if kind not in ('video','reading','course lesson'): raise ValueError('Choose a content type.')
    source=tidy(f.get('source',''),1000,False); content=tidy(f.get('content',''),6500)
    if len(re.findall(r'\w+',content))<12: raise ValueError('Paste at least 12 words of transcript, course notes or a paragraph.')
    if source:
        try: u=urlsplit(source)
        except ValueError: raise ValueError('Enter a valid HTTP or HTTPS source URL.')
        if u.scheme not in ('https','http') or not u.hostname or u.username or u.password: raise ValueError('Enter a valid HTTP or HTTPS source URL.')
    # Global text deduplication; identical material cannot farm XP under different titles.
    digest=hashlib.sha256(normalize(content).encode()).hexdigest()
    with db:
        try: i=db.execute('INSERT INTO quest_lessons(course,title,skill,kind,source,content,digest) VALUES(?,?,?,?,?,?,?)',(course,title,skill,kind,source,content,digest)).lastrowid
        except sqlite3.IntegrityError: raise ValueError('This material is already in your quest library. Revisit the original quest instead.')
    return i

def analyse(content):
    sentences=[s.strip() for s in re.split(r'(?<=[.!?])\s+|\n+',content) if len(s.strip())>=20]
    words=re.findall(r'\b[a-zA-Z][a-zA-Z0-9-]{3,}\b',content.lower())
    counts=Counter(w for w in words if w not in STOP)
    keys=[k for k,_ in counts.most_common(8)]
    ranked=sorted(enumerate(sentences),key=lambda p:(-sum(counts.get(w,0) for w in set(re.findall(r'\b\w+\b',p[1].lower()))),p[0]))[:3]
    excerpts=[s[:350] for _,s in sorted(ranked)] or [content[:350]]
    normalized=normalize(content)
    topics=[b[0] for b in BANK if re.search(r'\b'+re.escape(b[0])+r'\b',normalized)]
    return keys,excerpts,topics

def level(total):
    n=1; remaining=max(0,total); limit=100
    while remaining>=limit:
        remaining-=limit; n+=1; limit=100+25*(n-1)
    return n,remaining,limit

def get(db,i):
    row=db.execute('SELECT id,course,title,skill,kind,source,content FROM quest_lessons WHERE id=?',(i,)).fetchone()
    if not row: raise ValueError('Quest not found.')
    return row

def challenge(row,stage):
    keys,_,topics=analyse(row[6])
    if stage not in ('recall','application'): return None
    if topics:
        b=next(b for b in BANK if b[0]==topics[0]); return (b[1],b[2],b[5]) if stage=='recall' else (b[3],b[4],b[5])
    if stage=='recall' and keys:
        # Text-grounded fill-in-the-blank, not semantic understanding.
        for key in keys:
            matches=re.search(r'\b'+re.escape(key)+r'\b',row[6],re.I)
            if matches:
                start=max(0,matches.start()-85); end=min(len(row[6]),matches.end()+85)
                return ('Recall the missing term: '+row[6][start:matches.start()]+' ____ '+row[6][matches.end():end],(key,), 'Review the original material to reinforce recall.')
    return None

def award(db,row,stage,xp,evidence,detail):
    return db.execute('INSERT OR IGNORE INTO quest_events(lesson_id,skill,stage,xp,evidence,detail) VALUES(?,?,?,?,?,?)',(row[0],row[3],stage,xp,evidence,detail)).rowcount

def act(db,i,f):
    row=get(db,i); stage=f.get('stage',''); existing=lambda s:db.execute('SELECT 1 FROM quest_events WHERE lesson_id=? AND stage=?',(i,s)).fetchone()
    with db:
        # Acquire a write lock before checking so repeated submissions do not award twice.
        db.execute('UPDATE quest_lessons SET title=title WHERE id=?',(i,))
        if existing(stage): return 'Already completed. Your earned XP is retained; practice again without earning duplicate XP.'
        if stage=='exposure':
            if f.get('confirm')!='1': raise ValueError('Confirm you completed the material.')
            xp=5; evidence='Self-reported exposure'; detail='Read or watched material'; award(db,row,stage,xp,evidence,detail)
        elif stage=='reflection':
            if not existing('exposure'): raise ValueError('Complete exposure first.')
            detail=tidy(f.get('answer',''),2500)
            if len(detail.split())<15: raise ValueError('Describe what you learned in at least 15 words.')
            xp=10; evidence='Self-reported explanation (not graded)'; award(db,row,stage,xp,evidence,detail)
        elif stage in ('recall','application'):
            if not existing('exposure') or (stage=='application' and not existing('recall')): raise ValueError('Complete the preceding quest stage first.')
            c=challenge(row,stage)
            if not c: raise ValueError('No automatically scored challenge is available for this material.')
            answer=tidy(f.get('answer',''),200).casefold(); ok=answer in c[1]
            db.execute('INSERT INTO quest_attempts(lesson_id,stage,correct) VALUES(?,?,?)',(i,stage,int(ok)))
            if not ok: return 'Not quite. Review the material and try again. No XP was deducted.'
            aided=f.get('aided')!='no'
            xp=(10 if aided else 20) if stage=='recall' else (20 if aided else 50)
            evidence=('Answer checked; '+('assistance reported or unspecified' if aided else 'unaided status self-reported'))
            detail=c[0]; award(db,row,stage,xp,evidence,detail)
        elif stage=='project':
            if not existing('reflection'): raise ValueError('Complete your reflection before logging practical work.')
            detail=tidy(f.get('answer',''),2500)
            if len(detail.split())<20: raise ValueError('Describe the project, result and how you checked it in at least 20 words.')
            xp=15; evidence='Self-reported practical evidence (not independently verified)'; award(db,row,stage,xp,evidence,detail)
        else: raise ValueError('Unknown quest stage.')
    return f'+{xp} XP earned. Your effort counts. Keep applying what you learn.'

def dashboard(db,csrf):
    rows=db.execute('SELECT skill,SUM(xp) FROM quest_events GROUP BY skill ORDER BY SUM(xp) DESC').fetchall()
    cards=''
    for skill,total in rows:
        n,rem,limit=level(total)
        checked=db.execute("SELECT COALESCE(SUM(xp),0) FROM quest_events WHERE skill=? AND stage IN ('recall','application')",(skill,)).fetchone()[0]
        cards+=f'<div class="panel"><div class="kicker">Skill status · Lv. {n}</div><h2>{E(skill)}</h2><div class="metric">{rem} / {limit} XP</div><progress max="{limit}" value="{rem}" style="width:100%"></progress><p>{total} lifetime XP · {checked} from answer-checked tasks</p><small>Activity XP is not an IQ or proficiency score.</small></div>'
    lessons=db.execute('SELECT id,course,title,skill,kind FROM quest_lessons ORDER BY course COLLATE NOCASE,id').fetchall()
    course_stats=db.execute("SELECT course,COUNT(*),SUM(CASE WHEN EXISTS(SELECT 1 FROM quest_events e WHERE e.lesson_id=quest_lessons.id AND e.stage='exposure') THEN 1 ELSE 0 END) FROM quest_lessons GROUP BY course ORDER BY course").fetchall()
    course_cards=''.join(f'<div class="panel"><h2>{E(c)}</h2><p>{done}/{total} registered lessons explored</p><progress max="{total}" value="{done}" style="width:100%"></progress><small>Coverage of registered lessons only, not the entire external course.</small></div>' for c,total,done in course_stats)
    listings=''.join(f'<div class="panel"><div class="kicker">{E(course)} · {E(kind)}</div><h2><a href="/quests/lesson?id={i}">{E(title)}</a></h2><p>{E(skill)}</p></div>' for i,course,title,skill,kind in lessons)
    return f'''<div class="kicker">HUMANOVA / real-world skill system</div><h1>Ascension</h1><p><a href="/pathways">Plan your course, time and skill investment</a></p><p>Welcome, explorer. Each quest is a step toward a real capability. No streak penalties, no lost levels. Take breaks whenever you need.</p><div class="grid">{cards or '<p>No earned XP yet. Begin your first quest.</p>'}</div><div class="panel"><h2>Register a learning quest</h2><p>Choose any course, video or reading. Paste a transcript, permitted excerpt or your own notes. We extract key terms and source excerpts locally; we do not fetch or watch the URL.</p><form method="post" action="/quests/add">{csrf}<label>Course or playlist<input name="course" required maxlength="150"></label><label>Lesson title<input name="title" required maxlength="150"></label><label>Skill (use the same name for related lessons)<input name="skill" required maxlength="100" list="skills"></label><datalist id="skills">{''.join(f'<option value="{E(s)}">' for s,_ in rows)}</datalist><label>Content type<select name="kind"><option>video</option><option>reading</option><option>course lesson</option></select></label><label>Source URL (optional)<input name="source" maxlength="1000" type="url"></label><label>Transcript / paragraph / notes<textarea name="content" required maxlength="6500"></textarea></label><button>Create quest</button></form></div><h2>Course journey</h2><div class="grid">{course_cards}</div><h2>Quest library</h2>{listings or '<p>No quests registered yet.</p>'}'''

def render(db,i,csrf,message=''):
    row=get(db,i); _,course,title,skill,kind,source,content=row
    keys,excerpts,topics=analyse(content)
    completed={s:(xp,e) for s,xp,e in db.execute('SELECT stage,xp,evidence FROM quest_events WHERE lesson_id=?',(i,))}
    forms=''
    for stage,label,desc in [('exposure','Explore · 5 XP','Watch or read the material.'),('reflection','Understand · 10 XP','Explain the idea in your own words and why it matters.'),('recall','Recall · up to 20 XP','Retrieve a fact without looking at the source.'),('application','Apply · up to 50 XP','Solve a different problem using the same concept.'),('project','Create · 15 XP','Record practical work, results and validation. Self-reported.')]:
        c=challenge(row,stage)
        if stage in completed: body=f'<p>Completed · +{completed[stage][0]} XP · {E(completed[stage][1])}</p>'+(f'<p>{E(c[2])}</p>' if c else '')
        elif stage in ('recall','application') and not c: body='<p class="muted">No suitable checked task for this content yet. Use reflection and project evidence; automatic deep assessment is not available.</p>'
        elif stage!='exposure' and ('exposure' not in completed or stage=='application' and 'recall' not in completed or stage=='project' and 'reflection' not in completed): body='<p class="muted">Complete the preceding required stage first.</p>'
        else:
            fields='<label><input type="checkbox" name="confirm" value="1" required> I completed this material.</label><br>' if stage=='exposure' else '<label>Your explanation or project evidence<textarea name="answer" required maxlength="2500"></textarea></label>'
            if c: fields=f'<p>{E(c[0])}</p><label>Answer<input name="answer" required maxlength="200" autocomplete="off"></label><label>Did you use notes, AI or other help?<select name="aided"><option value="yes">Yes / prefer not to say</option><option value="no">No</option></select></label>'
            body=f'<form method="post" action="/quests/act">{csrf}<input type="hidden" name="id" value="{i}"><input type="hidden" name="stage" value="{stage}">{fields}<button>Complete stage</button></form>'
        forms+=f'<div class="panel"><h2>{E(label)}</h2><p>{E(desc)}</p>{body}</div>'
    counts=db.execute('SELECT stage,COUNT(*),SUM(correct) FROM quest_attempts WHERE lesson_id=? GROUP BY stage',(i,)).fetchall()
    history=''.join(f'<p>{E(s)}: {ok}/{n} correct attempts</p>' for s,n,ok in counts)
    failures=sum(n-ok for _,n,ok in counts)
    rescue_url='/rescue?'+urlencode({'topic':topics[0] if topics else title[:120]})
    rescue_note='Two or more incorrect attempts recorded. Try a different explanation.' if failures>=2 else 'Still unclear after reading or an explanation?'
    rescue=f'<div class="panel"><h2>Visual rescue</h2><p>{E(rescue_note)}</p><a class="btn" href="{E(rescue_url)}">Try a short video</a> <a class="btn" href="{E('/dynamic?'+urlencode({'topic':topics[0] if topics else title[:120]}))}">Try dynamic learning</a></div>'
    return f'''<a href="/quests">← Skill status</a><div class="kicker">{E(course)} / {E(skill)}</div><h1>{E(title)}</h1><p class="notice">{E(message)}</p><div class="panel"><h2>Content analysis</h2><p>Key terms: {E(', '.join(keys) or 'No English keywords detected')}</p><p>Selected source excerpts (not fact-checked):</p>{''.join(f'<blockquote>{E(x)}</blockquote>' for x in excerpts)}<p>Available checked topic: {E(', '.join(topics) or 'General text recall only')}</p><p>Real-world value: {E(VALUE[topics[0]] if topics else 'Practice recalling, explaining and applying '+skill+' to a concrete task.')} A completed quest records effort and evidence, not professional qualification.</p><details><summary>Source material</summary><p>{E(source)}</p><pre>{E(content)}</pre></details></div>{rescue}{forms}<div class="panel"><h2>Attempt history</h2>{history or '<p>No checked attempts yet.</p>'}<p class="muted">Earned XP is never deducted for errors. Correct answers are checked against a small answer bank, not proof of deep mastery.</p><form method="post" action="/quests/delete">{csrf}<input type="hidden" name="id" value="{i}"><label><input type="checkbox" name="confirm" value="1" required> Delete this lesson, answers and associated XP</label><br><button class="danger">Delete quest</button></form></div>'''

def delete(db,i,f):
    if f.get('confirm')!='1': raise ValueError('Confirm deletion.')
    with db:
        db.execute('DELETE FROM quest_events WHERE lesson_id=?',(i,)); db.execute('DELETE FROM quest_attempts WHERE lesson_id=?',(i,)); db.execute('DELETE FROM quest_lessons WHERE id=?',(i,))
