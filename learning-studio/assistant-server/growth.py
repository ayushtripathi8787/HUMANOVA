"""Evidence-informed encouragement, conditional growth plans and recorded practice reports."""
from html import escape
import future_routes as r
E=lambda x:escape(str(x),quote=True)
SOURCES={
 'learning':('Donoghue & Hattie (2021), A Meta-Analysis of Ten Learning Techniques','https://www.frontiersin.org/journals/education/articles/10.3389/feduc.2021.581216/full','Research synthesis','Practice testing and distributed practice were among the most effective learning techniques reviewed.','Supports spaced recall and testing; does not establish IQ gains or mastery of a profession.'),
 'skills':('OECD (2024), Survey of Adult Skills 2023 findings','https://www.oecd.org/en/about/news/press-releases/2024/12/adult-skills-in-literacy-and-numeracy-declining-or-stagnating-in-most-oecd-countries.html','Population survey','Higher numeracy was associated with employment, wages and life satisfaction.','Association is not causation or a personal earnings forecast; countries and jobs differ.'),
 'use':('OECD (2026), How Workers Use, or Don’t Use, their Skills in the Workplace','https://www.oecd.org/en/publications/how-workers-use-or-don-t-use-their-skills-in-the-workplace_0e7c6dc9-en.html','Adult skills survey analysis','High proficiency does not always translate into opportunities to use skills at work.','Practice and access both matter; the report does not predict an individual outcome.'),
 'market':('World Economic Forum (2025), Future of Jobs Report: Skills Outlook','https://www.weforum.org/publications/the-future-of-jobs-report-2025/3-skills-outlook','Employer survey / outlook','Employers anticipate growing importance for technology literacy and analytical and systems thinking.','Global employer expectations are not observed future outcomes or local vacancy data.')}
# Conditional educational scenarios, not extrapolated outcomes.
YEARS={
 'Employment / apprenticeship':('Build a work sample and compare actual role requirements.','Seek suitable supervised or entry-level work; collect feedback.','Develop specialist responsibility and document outcomes for progression.','Evaluate progression, compensation and alternative roles using real offers.'),
 'Formal qualification':('Compare recognized programs, eligibility and fees.','Complete feasible prerequisite or credential milestones.','Apply the learning in supervised projects; check actual recognition.','Review further credentials against cost and career outcomes.'),
 'Independent services':('Create a sample service and investigate lawful demand.','Test a small permitted engagement; track revenue and expenses.','Improve delivery, quality and repeat-client relationships if viable.','Assess sustainable net income and diversify or stop if needed.'),
 'Product or business':('Interview potential users and build a low-cost proof of concept.','Test demand, costs and safety; pilot only if appropriate.','Refine the product and operations using real usage and cost data.','Evaluate sustainable sales, licensing or a pivot; avoid assuming growth.'),
 'Research and innovation':('Define a question and review published evidence.','Conduct a safe, supervised reproducible investigation where feasible.','Build a research portfolio and seek suitable collaborators or funding.','Evaluate repeatable findings, publications or technology transfer options.'),
 'Improve current role':('Measure a work baseline with authorization.','Pilot a bounded improvement and document feedback.','Take on more complex responsibilities if available.','Compare documented impact, role progression and alternatives.'),
 'Explore adjacent field':('Compare two fields through sample tasks and practitioner input.','Test the preferred route before major commitments.','Build transferable experience and reassess fit.','Review whether to specialize, combine disciplines or change direction.'),
 'Self-directed portfolio':('Complete one small independently checked project.','Build several work samples and request expert feedback.','Develop a coherent portfolio of increasingly complex projects.','Review how the portfolio supports employment, services or original products.')}
DOMAIN={
 'engineering':('Testable design, measurement and troubleshooting','Working prototype, test record and design explanation'),
 'computing':('Algorithmic thinking, debugging and evaluation','Tested application or reproducible analysis'),
 'law':('Evidence evaluation, argument and source verification','Fictional case analysis with checked citations'),
 'health':('Scientific literacy, evidence and ethical reasoning','Non-clinical literature review with verified sources'),
 'science':('Hypothesis testing, quantitative reasoning and reproducibility','Reproducible public-data analysis or supervised experiment'),
 'business':('Numeracy, decision analysis and market evaluation','Cost model with checked assumptions'),
 'creative':('Ideation, iteration and critique','Original portfolio piece with documented revisions'),
 'education':('Explanation, assessment and communication','Sample lesson and evaluation rubric'),
 'public':('Systems thinking, evidence and trade-off analysis','Public-data policy comparison'),
 'practical':('Diagnosis, safety and process verification','Safe supervised task record or simulation'),
 'general':('Reasoning, recall and independent verification','Small independently checked project')}

def source(key):
    name,url,kind,finding,limit=SOURCES[key]
    return f'<div class="panel"><small>{E(kind)}</small><h3><a href="{E(url)}" target="_blank" rel="noopener noreferrer">{E(name)}</a></h3><p>{E(finding)}</p><p><strong>What this does not establish:</strong> {E(limit)}</p></div>'

def roadmap(name):
    return '<details><summary>Explore 1–5 year growth scenario</summary><p>Illustrative milestones, not forecasts. Progress depends on time, resources, eligibility and verified results.</p><ol>'+''.join(f'<li><strong>{label}:</strong> {E(step)}</li>' for label,step in zip(('Year 1','Year 2','Year 3','Years 4–5'),YEARS[name]))+'</ol></details>'

def render(db,detail,domain):
    branch=r.branch_name(detail) or 'your chosen field'
    skill=detail.get('skill_note','').strip() or detail.get('skill') or branch
    focus,proof=DOMAIN.get(detail.get('related') or domain,DOMAIN['general'])
    attempts=db.execute("SELECT substr(created,1,4),count(*),sum(score),sum(total) FROM attempts WHERE mode='human' GROUP BY 1 ORDER BY 1").fetchall()
    practice=db.execute('SELECT substr(created,1,4),count(*),sum(correct) FROM learner_practice GROUP BY 1 ORDER BY 1').fetchall()
    rows=''.join(f'<tr><td>{E(y)}</td><td>Electronics quiz, unaided</td><td>{n}</td><td>{s}/{t}</td></tr>' for y,n,s,t in attempts)+''.join(f'<tr><td>{E(y)}</td><td>Reasoning practice, mixed contexts</td><td>{n}</td><td>{s}/{n}</td></tr>' for y,n,s in practice)
    activity=sum(x[1] for x in attempts)+sum(x[1] for x in practice)
    appreciation='Thank you for making time for your development. Your choices remain yours.'
    if activity: appreciation+=f' You have recorded {activity} practice or quiz sessions. Reviewing what worked and what needs attention is a useful next step.'
    else: appreciation+=' Choosing a direction and trying a first exercise is a meaningful starting point; there is no need to know everything today.'
    routes=''.join(f'<div class="panel"><h3>{E(name)}</h3><p><strong>Potential value:</strong> {E(r.ROUTES[name][1])}</p><p><strong>Trade-offs:</strong> {E(r.ROUTES[name][3])}</p>{roadmap(name)}</div>' for name in r.recommend(detail))
    return f'''<h1>Status Window</h1><section class="panel"><h2>Thank you for investing in yourself</h2><p>{E(appreciation)}</p><p>Confidence should grow from evidence, not pressure or comparison with other people. You can pause, change direction or choose a smaller goal.</p></section><section class="panel"><h2>Your skill: {E(skill)}</h2><p>Context: {E(branch)}. Suggested focus: {E(focus)}.</p><p><strong>Evidence to build:</strong> {E(proof)}. Try a small task without hints, check the result, record corrections, then revisit a different task after a delay.</p><p>Potential long-term value: transferable skills, verified work samples, better decisions and access to suitable opportunities. No skill or outcome is guaranteed; custom skills use a broad domain template.</p><h3>Skill growth over time</h3><ol><li><strong>Year 1:</strong> Learn foundations of {E(skill)} and produce a checked work sample.</li><li><strong>Year 2:</strong> Attempt unfamiliar tasks independently and seek qualified feedback.</li><li><strong>Year 3:</strong> Apply the skill to increasingly complex authorized projects, measuring quality and effort.</li><li><strong>Years 4–5:</strong> Combine the skill with adjacent expertise and review actual career, product or decision outcomes.</li></ol><p>Illustrative skill milestones, not a prescribed pace. You may progress earlier or later.</p><a href="/interests">Change your goals or field</a> · <a href="/cognition">Practice reasoning</a></section><h2>Year-by-year possibilities for all eight routes</h2><p>Explore several paths; you do not need to choose one permanently.</p>{routes}<h2>Why these skills and methods matter</h2><p>Curated broad research and employer evidence, not a branch-specific salary or market forecast. Sources are fixed in this release; verify current local requirements separately.</p>{''.join(source(k) for k in SOURCES)}<section class="panel"><h2>Your actual annual activity report</h2><p>Recorded results only. No predicted IQ, salary or invented growth. Quiz and reasoning results use different tasks and cannot be treated as directly comparable or as proof of skill mastery. Changing careers does not relabel prior practice; reasoning contexts may be mixed. Reports reflect currently retained records.</p>{('<div class="scroll"><table><thead><tr><th>Year (UTC)</th><th>Activity</th><th>Sessions</th><th>Correct / items</th></tr></thead><tbody>'+rows+'</tbody></table></div>') if rows else '<p>No recorded activity yet. Start with a small exercise and return here to see your actual results.</p>'}</section>'''
