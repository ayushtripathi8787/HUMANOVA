"""Transparent career exploration: self-report, practical exposure, and conditional routes.
No salary prediction, aptitude inference, or professional eligibility determination.
"""
from html import escape
E=lambda x:escape(str(x),quote=True)
FIELDS={'access':('No access yet','Books / online resources only','Simulation or personal practice','School / college lab or workshop','Mentor or supervised internship','Workplace tools and real projects','Own equipment / business resources'),
'exposure':('Never tried a task','Observed someone doing it','Completed a guided task','Completed a familiar task independently','Completed and verified an unfamiliar task'),
'education':('School education','Diploma / vocational training','Undergraduate studies','Completed undergraduate degree','Postgraduate studies','Completed postgraduate degree','Professional qualification','Self-directed learning'),
'mentor':('No mentor available','Online community','Teacher / mentor','Workplace supervisor / expert'),
 'time':('Less than 2 hours/week','2–5 hours/week','6–10 hours/week','More than 10 hours/week'),
'budget':('Free resources only','Small budget for learning','Can fund equipment or training','Employer / institution may sponsor'),
'benefit':('Income and financial stability','Build useful products or tangible assets','Better professional decisions','Formal qualification / career progression','Independent work / business','Research and discovery','Explore before committing'),
'route':('Employment / apprenticeship','Formal qualification','Independent services','Product or business','Research and innovation','Improve current role','Explore adjacent field','Self-directed portfolio')}
RELATED={'engineering':'Engineering and physical systems','law':'Law and policy','computing':'Computing and AI','health':'Health and life sciences','science':'Science and research','business':'Business and finance','creative':'Creative and design','education':'Education and learning','public':'Public service and environment','practical':'Technical trades and operations','general':'Another field / general reasoning'}
ROUTES={
'Employment / apprenticeship':('Income and financial stability','Potential salary, work experience, professional network and access to tools.','Find entry-level roles or supervised placements; compare real job descriptions and prerequisites.','Hiring, location, qualification and competition; earnings are not guaranteed.'),
'Formal qualification':('Formal qualification / career progression','A recognized credential where applicable; possible eligibility for additional roles.','Check accredited programs, entry requirements, fees, duration and licensing in your region.','Tuition, time and opportunity cost; recognition varies.'),
'Independent services':('Independent work / business','Potential fees for permitted services, a portfolio and client relationships.','Define a small, lawful service; test demand with sample work and compare costs.','Client acquisition, contracts, taxes, professional licensing and variable income.'),
'Product or business':('Build useful products or tangible assets','Potential prototypes, tools, reusable assets, licensing or sales revenue.','Validate a problem and customer demand; create a low-cost proof of concept.','Capital, safety, compliance, intellectual property, maintenance and uncertain demand.'),
'Research and innovation':('Research and discovery','Potential research outputs, documented inventions, grants or technical credibility.','Frame a question, review evidence, find mentorship and plan a safe reproducible study.','Research access, funding, ethics approval and uncertain results.'),
'Improve current role':('Better professional decisions','Potential time savings, better work quality, stronger decisions and promotion evidence.','Choose a real task you are authorized to perform; measure a baseline and propose an improvement.','Employer approval, confidentiality, workload; promotion or pay increases are not guaranteed.'),
'Explore adjacent field':('Explore before committing','Better-informed career choices and transferable skills without immediate commitment.','Compare two related fields using a small sample project, a practitioner interview and public job requirements.','Exploration takes time and does not establish professional eligibility.'),
'Self-directed portfolio':('Explore before committing','Reusable work samples, practical skill evidence and potentially stronger applications.','Build a small publicly shareable or private practice project with an explicit quality checklist.','May not substitute for credentials; use free/simulated resources when access is limited.')}
FIELD_EXAMPLES={
'engineering':('a low-risk simulation or testable prototype','technical design, testing or supervised engineering work'),
'computing':('a small application with documented tests','software development, data work or model evaluation'),
'law':('a fictional case analysis with cited public sources','legal research or authorized supervised work'),
'health':('a non-clinical literature review or fictional data exercise','research or properly qualified supervised work'),
'science':('a reproducible literature or public-data experiment','research assistance or laboratory training'),
'business':('a mock market analysis and cost model','operations, research or business planning'),
'creative':('a small original design portfolio','design, production or creative services'),
'education':('a sample lesson and evaluation plan','teaching support or learning design'),
'public':('a public-data policy analysis','policy research or public service'),
'practical':('a safe supervised maintenance checklist or simulation','technical operations or apprenticeship'),
'general':('a small documented project using safe available resources','a supervised or entry-level activity in the field')}

def fields(d):
    def select(k,items):
        pairs=items.items() if isinstance(items,dict) else ((v,v) for v in items)
        return '<select name="'+E(k)+'"><option value="">Not specified / prefer not to say</option>'+''.join(f'<option value="{E(v)}"'+(' selected' if d.get(k)==v else '')+f'>{E(t)}</option>' for v,t in pairs)+'</select>'
    def field(k,title):return f'<label>{E(title)}</label>'+select(k,FIELDS[k])
    return f'''<section class="panel"><h2>Access, experience and future opportunities</h2><p>Optional adult profile. Age helps contextualize educational stage and eligibility checks, not intelligence. Do not enter your date of birth, exact address, salary or confidential work information. This private pilot is for adults only.</p><label>Age in years (18+, optional)</label><input type="number" name="age" min="18" max="120" value="{E(d.get('age',''))}"><label>Country or broad region (optional; for your own eligibility research)</label><input name="region" maxlength="80" value="{E(d.get('region',''))}"><label>Closest related field for your custom branch (you decide; optional)</label>{select('related',RELATED)}{field('education','Current education / qualification')}{field('access','What access do you actually have to this field?')}{field('exposure','What have you actually done in this field? (self-report)')}{field('mentor','Access to mentors or supervision')}{field('time','Time available for development')}{field('budget','Resources you can commit')}{field('benefit','What benefit matters most to you?')}{field('route','Which future route are you considering?')}<label>Describe a task you completed, how you checked it, or a barrier to access (optional)</label><textarea name="evidence_note" maxlength="600">{E(d.get('evidence_note',''))}</textarea></section>'''

def validate(f):
    d={}
    age=f.get('age','').strip()
    if age:
        if not age.isascii() or not age.isdecimal() or len(age)>3 or not 18<=int(age)<=120: raise ValueError('This pilot is for consenting adults aged 18–120. Age may be left blank.')
        d['age']=int(age)
    for k,opts in (*FIELDS.items(),('related',RELATED)):
        v=f.get(k,'')
        if v and v not in opts: raise ValueError('Invalid choice: '+k)
        d[k]=v
    for k,n in [('region',80),('evidence_note',600)]:
        v=f.get(k,'').strip()
        if len(v)>n: raise ValueError('Response too long: '+k)
        d[k]=v
    return d

def branch_name(d):
    return d.get('branch_note','').strip() or (d.get('branch','') if d.get('branch')!='Other / self-described' else '')

def recommend(d):
    low=d.get('access') in FIELDS['access'][:2] or d.get('budget')==FIELDS['budget'][0]
    def rank(name):
        return (4*(d.get('route')==name)+3*(d.get('benefit')==ROUTES[name][0])+2*(low and name in ('Self-directed portfolio','Explore adjacent field'))+2*(d.get('access')==FIELDS['access'][5] and name=='Improve current role'))
    return sorted(ROUTES,key=rank,reverse=True)

def render(d,domain):
    branch=branch_name(d) or 'your chosen field'
    related=d.get('related') or domain or 'general'
    sample,work=FIELD_EXAMPLES.get(related,FIELD_EXAMPLES['general'])
    context=[]
    for k,label in [('age','Age (optional)'),('region','Region'),('education','Education'),('access','Field access'),('exposure','Reported practical exposure'),('mentor','Mentor access'),('time','Available time'),('budget','Resource budget'),('benefit','Desired benefit'),('route','Preferred route'),('evidence_note','Your experience / barriers')]:
        if d.get(k):context.append(f'<p><strong>{E(label)}:</strong> {E(d[k])}</p>')
    access=d.get('access','')
    if access in FIELDS['access'][:2] or not access: advice='Start with free public resources, simulations or observation; seek supervised access before buying equipment or attempting regulated work.'
    elif access in FIELDS['access'][2:5]: advice='Use a small supervised or simulated project to test your skills. Ask for feedback and document the result.'
    else: advice='Use authorized resources for a bounded project, record a baseline and verify results; respect safety and confidentiality.'
    if d.get('age'):
        advice+=' Check any published age-related entry or apprenticeship requirements for your region; age does not determine knowledge or potential.'
    if d.get('time')==FIELDS['time'][0]: advice+=' Start with one short practice session per week and a small milestone.'
    elif d.get('time')==FIELDS['time'][1]: advice+=' Plan a weekly learning session and a practical exercise.'
    elif d.get('time'): advice+=' Allocate time to learning, practice and independent verification.'
    if d.get('budget')==FIELDS['budget'][0]: advice+=' Prefer free materials and avoid paid commitments until you have compared alternatives.'
    if d.get('mentor')==FIELDS['mentor'][0]: advice+=' Look for a trustworthy practitioner or community for feedback; do not attempt supervised-only tasks alone.'
    if d.get('exposure') in FIELDS['exposure'][:3]: advice+=' Begin with a guided example, then try an equivalent task without hints.'
    elif d.get('exposure') in FIELDS['exposure'][3:]: advice+=' Try an unfamiliar task first, explain your reasoning and independently check the result.'
    cards=[]
    for name in recommend(d):
        target,benefit,step,risk=ROUTES[name]
        tags=[]
        if d.get('route')==name:tags.append('Your selected route')
        if d.get('benefit')==target:tags.append('Matches your stated benefit')
        if name=='Self-directed portfolio' and access in FIELDS['access'][:2]:tags.append('Can start with limited access')
        if name=='Improve current role' and access==FIELDS['access'][5]:tags.append('Matches your workplace access')
        specific= f' Example in {branch}: {sample}.' if name in ('Self-directed portfolio','Product or business','Research and innovation','Explore adjacent field') else f' Explore {work} in {branch}.' if name in ('Employment / apprenticeship','Independent services') else ''
        cards.append(f'<div class="panel"><h3>{E(name)}</h3><small>{E(" · ".join(tags) or "Alternative to explore")}</small><p><strong>Potential benefit:</strong> {E(benefit)}</p><p><strong>First action:</strong> {E(step+specific)}</p><p><strong>Trade-offs and prerequisites:</strong> {E(risk)}</p><p><a href="/growth">Explore yearly milestones and research evidence</a></p></div>')
    custom='<p>Custom branch accepted as entered. The closest field you selected drives these templates. If none is chosen, the career field or general reasoning is used. No automatic expertise or free-text interpretation is claimed.</p>' if d.get('branch_note') else ''
    return f'<section class="panel"><h2>Future route explorer: {E(branch)}</h2>{custom}{"".join(context)}<h3>Starting point based on your reported access</h3><p>{E(advice)}</p><p>Suggested skill evidence: {E(sample)}. The answers above are self-report; only practical exercises can establish demonstrated performance.</p><p>All eight broad routes are shown. Ordering reflects selected goals and access, not probability of success. Earnings, tangible assets and decision benefits are conditional; no market rates, investment recommendations, or guarantees. Check local eligibility, costs and regulations before committing.</p><div class="grid">{"".join(cards)}</div></section>'
