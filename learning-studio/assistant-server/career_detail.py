"""Optional specialization and work profile; choices are self-reported, never aptitude scores."""
from html import escape
import json
import future_routes
E=lambda x:escape(str(x),quote=True)
# Career-specific specializations, intentionally non-exhaustive.
BRANCHES={
'Lawyer':'Criminal law|Civil litigation|Corporate law|Constitutional law|Intellectual property|Family law|Cyber law|Tax law|Labour law|Environmental law',
'Judge':'Civil matters|Criminal matters|Commercial disputes|Constitutional matters|Administrative matters',
'Legal researcher':'Case law|Legislation|Comparative law|Human rights|Legal technology',
'Legal compliance specialist':'Corporate compliance|Data protection|Financial compliance|Employment compliance|Regulatory affairs',
'Electronics engineer':'Embedded systems|VLSI / semiconductor design|PCB and hardware design|IoT and sensor systems|RF and wireless communication|Digital signal processing|Power electronics|Instrumentation and control|Robotics and automation|Telecommunications',
'Mechanical engineer':'Machine design|Thermal engineering|Manufacturing|Automotive|Mechatronics|HVAC|Materials engineering',
'Civil engineer':'Structural engineering|Geotechnical engineering|Transportation|Water resources|Construction management|Environmental engineering',
'Electrical engineer':'Power systems|Electrical machines|Renewable energy|Control systems|Industrial automation|Electrical design',
'Robotics engineer':'Robot perception|Robot control|Embedded robotics|Mobile robots|Industrial robots|Human-robot interaction',
'Aerospace engineer':'Aerodynamics|Propulsion|Avionics|Flight control|Structures|Space systems',
'Software engineer':'Frontend|Backend|Full stack|Mobile apps|DevOps|Systems programming|Software testing',
'AI researcher':'Machine learning|Natural language processing|Computer vision|AI agents|AI safety and evaluation|Edge AI',
'Cybersecurity analyst':'Security operations|Defensive security|Risk management|Digital forensics|Application security|Cloud security',
'Data scientist':'Statistics|Data engineering|Predictive modelling|Business analytics|Data visualization',
'Game developer':'Game programming|Game design|Graphics|Interactive storytelling|Game testing',
'Doctor':'General medicine|Surgery|Paediatrics|Public health|Clinical research|Medical education',
'Nurse':'Community nursing|Critical care|Medical-surgical nursing|Nursing education|Public health',
'Pharmacist':'Clinical pharmacy|Pharmaceutical formulation|Drug safety|Quality control|Regulatory affairs',
'Biomedical researcher':'Molecular biology|Biomedical devices|Biostatistics|Cell biology|Translational research',
'Physiotherapist':'Musculoskeletal rehabilitation|Neurological rehabilitation|Sports rehabilitation|Research',
'Physicist':'Quantum physics|Condensed matter|Optics|Astrophysics|Computational physics',
'Chemist':'Organic chemistry|Inorganic chemistry|Analytical chemistry|Physical chemistry|Materials chemistry',
'Biologist':'Genetics|Ecology|Microbiology|Cell biology|Bioinformatics',
'Astronomer':'Observational astronomy|Planetary science|Cosmology|Instrumentation|Computational astronomy',
'Mathematician':'Pure mathematics|Applied mathematics|Probability|Optimization|Numerical analysis',
'Entrepreneur':'Technology startups|Services|Manufacturing|Retail|Social enterprise',
'Accountant':'Financial reporting|Auditing|Management accounting|Taxation|Cost accounting',
'Financial analyst':'Corporate finance|Financial modelling|Risk analysis|Economic research|Portfolio research',
'Product manager':'Product discovery|Product strategy|Technical products|User research|Product analytics',
'Marketing specialist':'Digital marketing|Brand strategy|Market research|Content strategy|Marketing analytics',
'Architect':'Residential design|Commercial design|Urban design|Sustainable design|Building technology',
'Graphic designer':'Brand identity|Typography|UI design|Illustration|Motion graphics',
'Writer':'Fiction|Nonfiction|Technical writing|Journalism|Screenwriting',
'Filmmaker':'Direction|Cinematography|Editing|Documentary|Screenwriting',
'Musician':'Composition|Performance|Music production|Music education|Sound design',
'Animator':'2D animation|3D animation|Character animation|Motion design|Visual effects',
'Teacher':'Primary education|Secondary education|STEM education|Language education|Special education',
'Professor':'Teaching|Academic research|Curriculum development|Research supervision|Higher education administration',
'Psychologist':'Cognitive psychology|Educational psychology|Social psychology|Organizational psychology|Research methods',
'Social worker':'Community development|Child and family services|Disability support|Social policy|Community research',
'Education researcher':'Learning science|Assessment design|Educational technology|Curriculum research|Education policy',
'Civil servant':'Public administration|Revenue administration|Development administration|Public finance|Governance',
'Policy analyst':'Economic policy|Education policy|Technology policy|Social policy|Environmental policy',
'Diplomat':'International relations|Trade policy|Public diplomacy|Multilateral affairs|Development cooperation',
'Environmental scientist':'Air quality|Water quality|Climate science|Ecology|Environmental monitoring',
'Urban planner':'Transport planning|Land use|Housing|Infrastructure planning|Sustainable cities',
'Electrician':'Residential installations|Industrial maintenance|Control panels|Electrical testing|Renewable energy installations',
'Technician':'Electronics testing|Instrumentation|Mechanical servicing|IT support|Industrial maintenance',
'Mechanic':'Automotive|Industrial machinery|Diesel engines|Equipment servicing|Diagnostics',
'Manufacturing specialist':'Production planning|Quality assurance|Process improvement|Automation|Industrial safety',
'Logistics coordinator':'Inventory|Transport|Warehouse operations|Supply chain planning|Distribution',
'Agriculture specialist':'Crop science|Soil management|Precision agriculture|Irrigation|Agricultural technology',
}
BRANCHES={k:tuple(v.split('|')) for k,v in BRANCHES.items()}
WORK={
'engineering':'Research and development|Circuit or system design|Firmware development|Simulation and modelling|Prototype building|Testing and validation|Installation and integration|Maintenance and troubleshooting|Project coordination|Technical documentation|Manufacturing and quality',
'law':'Legal research|Drafting and documentation|Case analysis|Advocacy and negotiation|Compliance review|Client consultation|Academic study',
'computing':'Software development|AI model development|Debugging and testing|Data analysis|System administration|Research|Product integration|Technical documentation',
'health':'Academic study|Scientific research|Patient-facing work|Laboratory work|Quality and safety|Health education|Device development',
'science':'Literature research|Experimental design|Laboratory experiments|Data analysis|Mathematical modelling|Instrumentation|Scientific communication',
'business':'Market research|Business planning|Financial analysis|Operations|Sales and marketing|Product development|Team coordination',
'creative':'Concept development|Design|Writing and storytelling|Production|Editing|User research|Portfolio building',
'education':'Teaching|Lesson design|Assessment|Learning research|Mentoring|Community support|Curriculum development',
'public':'Policy research|Public administration|Field work|Community engagement|Data analysis|Project implementation|Environmental monitoring',
'practical':'Repair and troubleshooting|Installation|Equipment testing|Production|Inspection|Process improvement|Inventory and logistics',
}
WORK={k:tuple(v.split('|')) for k,v in WORK.items()}
STAGES=('Exploring a future career','Student / learner','Intern / trainee','Early-career professional','Experienced professional','Career transition','Independent project / self-employed')
LEVELS=('No hands-on experience yet','Can follow step-by-step instructions','Can complete familiar tasks independently','Can troubleshoot and explain my decisions','Can design and validate unfamiliar solutions')
GOALS={'logic':'Improve logical and structured reasoning','numeracy':'Improve mathematical and quantitative reasoning','evidence':'Evaluate evidence and research independently','planning':'Improve planning, diagnosis and problem-solving','creative':'Generate original designs and ideas','communication':'Communicate and defend my reasoning','technical':'Build practical domain-specific skills','independence':'Reduce reliance on AI and hints'}
SKILLS={
'engineering':'Circuit analysis|Embedded programming|PCB design|Simulation|Sensor integration|Testing and measurement|Technical documentation|Systems design|Mathematics',
'law':'Legal research|Argument construction|Case comparison|Evidence evaluation|Legal writing|Negotiation|Statutory interpretation',
'computing':'Programming|Algorithms|Debugging|System design|Model evaluation|Data analysis|Software testing',
'health':'Scientific literacy|Research methods|Evidence evaluation|Quantitative reasoning|Communication|Ethical reasoning',
'science':'Hypothesis design|Experiment planning|Data interpretation|Statistics|Mathematical modelling|Scientific writing',
'business':'Financial literacy|Market research|Strategic planning|Quantitative analysis|Product discovery|Communication',
'creative':'Ideation|Visual reasoning|Design iteration|Storytelling|Critique|Technical production',
'education':'Explanation|Curriculum design|Assessment literacy|Research methods|Feedback|Communication',
'public':'Policy analysis|Evidence evaluation|Systems thinking|Quantitative reasoning|Ethical reasoning|Public communication',
'practical':'Diagnostics|Measurement|Process planning|Quality control|Documentation|Safety reasoning',
}
SKILLS={k:tuple(v.split('|')) for k,v in SKILLS.items()}
GENERAL=('Exploration','Research','Design','Practical work','Communication','Learning','Other')
OTHER='Other / self-described'

def options(name,values,current=''):
    return '<select name="'+E(name)+'"><option value="">Not selected</option>'+''.join(f'<option value="{E(v)}"'+(' selected' if v==current else '')+f'>{E(v)}</option>' for v in (*values,OTHER))+'</select>'
def field(label,name,values,p): return f'<label>{E(label)}</label>'+options(name,values,p.get(name,''))
def note(label,name,p): return f'<label>{E(label)} (optional)</label><textarea name="{E(name)}" maxlength="600">{E(p.get(name,""))}</textarea>'
def domain_for(p,careers): return careers.get(p.get('primary'))
def save(p,f,careers):
    if not p: raise ValueError('Save your career interests first.')
    if f.get('consent')!='1': raise ValueError('Consent is required.')
    career=p.get('primary',''); domain=domain_for(p,careers)
    if f.get('career')!=career: raise ValueError('Your career selection changed. Reopen the specialization form.')
    allowed={'branch':BRANCHES.get(career,GENERAL),'work':WORK.get(domain,GENERAL),'stage':STAGES,'level':LEVELS,'skill':SKILLS.get(domain,GENERAL),'goal':tuple(GOALS.values()),'second_goal':tuple(GOALS.values())}
    d={'career':career}
    for name,vals in allowed.items():
        value=f.get(name,'')
        if value not in ('',OTHER,*vals): raise ValueError('Invalid selection for '+name+'.')
        d[name]=value
    for name in ('branch_note','work_note','goal_note','skill_note','project_note'):
        value=f.get(name,'').strip()
        if len(value)>600: raise ValueError('Written responses must be at most 600 characters.')
        d[name]=value
    if d["branch"]==OTHER and not d["branch_note"]: raise ValueError("Please name your custom branch, or leave the branch unselected.")
    d.update(future_routes.validate(f))
    return d

def render(p,csrf,careers):
    if not p: return '<h1>Career specialization</h1><p>Save your career interests before choosing a specialization.</p><a href="/interests">Career interests</a>'
    career=p.get('primary',''); domain=domain_for(p,careers); d=p.get('detail',{})
    if d.get('career')!=career: d={}
    return f'''<h1>Explore your specialization</h1><p>Career: <strong>{E(career or 'Not decided')}</strong>. These are your preferences and experience, not a test of competence. You can choose another career in Interests.</p><form method="post" action="/interests/detail">{csrf}<input type="hidden" name="career" value="{E(career)}"><section class="panel"><h2>Branch and professional context</h2>{field('Specialization / branch','branch',BRANCHES.get(career,GENERAL),d)}{note('Specify another branch or sub-specialization','branch_note',d)}{field('Current career stage','stage',STAGES,d)}{field('Main type of work or work you would like to try','work',WORK.get(domain,GENERAL),d)}{note('What do you actually do? Describe a typical task, without confidential details','work_note',d)}{field('How independently can you perform tasks? (self-report)','level',LEVELS,d)}</section><section class="panel"><h2>What do you want to develop?</h2>{field('Technical or domain skill','skill',SKILLS.get(domain,GENERAL),d)}{note('Other skills or tools you want to master','skill_note',d)}{field('Primary development goal','goal',tuple(GOALS.values()),d)}{field('Secondary development goal','second_goal',tuple(GOALS.values()),d)}{note('Explain your motivation or target outcome','goal_note',d)}{note('Describe a project or challenge you would like to complete independently','project_note',d)}</section>{future_routes.fields(d)}<section class="panel"><label><input type="checkbox" name="consent" value="1" required> Store my profile for personal learning.</label><button>Save and personalize my learning</button></section></form><a href="/interests">Return to interests</a>'''

def goal_key(d): return next((k for k,v in GOALS.items() if v==d.get('goal')),None)
def summary(d,domain=None):
    if not d: return ''
    labels={'branch':'Specialization','branch_note':'Additional branch','stage':'Career stage','work':'Work type','work_note':'Your work','level':'Self-reported experience','skill':'Skill to develop','skill_note':'Additional skills','goal':'Primary goal','second_goal':'Secondary goal','goal_note':'Motivation','project_note':'Target project'}
    rows=''.join(f'<p><strong>{E(label)}:</strong> {E(d[k])}</p>' for k,label in labels.items() if d.get(k))
    g=goal_key(d)
    suggestions={'logic':'Practice deriving conclusions from explicit conditions. Explain why alternatives do not follow.','numeracy':'Practice units, estimates and quantitative comparisons, then verify calculations independently.','evidence':'Compare independent sources and design checks before accepting claims.','planning':'Break a problem into testable steps; check one assumption at a time.','creative':'Generate several designs and compare their constraints; this pilot does not score originality.','communication':'Explain your reasoning and identify possible objections; written answers need manual review.','technical':'Choose a small domain project and break it into prerequisites. The pilot offers general reasoning, not full technical training.','independence':'Attempt each task unaided before requesting guidance; test transfer on a different task later.'}
    advice=suggestions.get(g,'Start with a small task and explain your approach before seeking assistance.')
    branch_steps={
        'Embedded systems':('GPIO and peripheral fundamentals','Write a small firmware module and explain the timing and state transitions','Test on known inputs and diagnose one failure independently'),
        'VLSI / semiconductor design':('Digital logic and HDL fundamentals','Design a small RTL block and its testbench','Review simulation results against the specification'),
        'PCB and hardware design':('Read schematics and component datasheets','Design a small circuit and review component choices','Check the schematic and PCB against a requirements checklist'),
        'IoT and sensor systems':('Sensor interfaces, units and communication fundamentals','Specify a small sensor integration and data flow','Compare readings against a reference and document uncertainty'),
        'Corporate law':('Read a fictional agreement and identify its key clauses','Compare interpretations using the text and stated rules','Write a reasoned conclusion with assumptions and objections'),
        'Criminal law':('Separate facts, allegations and evidence in a fictional case','Compare alternative arguments using the supplied evidence','Explain what the evidence supports and what remains uncertain'),
    }
    steps=branch_steps.get(future_routes.branch_name(d),('Review the fundamentals of your selected field','Complete a small task in your selected work area','Explain and independently verify the result'))
    level=d.get('level','')
    pacing=('Begin with an example and short guided tasks, then gradually remove hints.' if level in LEVELS[:2] else 'Try an independent task first, then request targeted feedback.' if level in LEVELS[2:] else 'Use a short baseline task to choose an appropriate starting point.')
    plan='<ol>'+''.join(f'<li>{E(x)}</li>' for x in steps)+'</ol>'
    focus=d.get('skill','')
    focus_text=f'<p><strong>Chosen skill focus:</strong> {E(focus)}. Use this skill when selecting a small project.</p>' if focus and focus!=OTHER else ''
    # Goal-based recommendation is transparent, never interpreted as demonstrated ability.
    return f'<section class="panel"><h2>Your professional development profile</h2>{rows or "No details selected."}<h3>Suggested next step</h3><p>{E(advice)}</p>{focus_text}<h3>Suggested learning sequence</h3>{plan}<p>{E(pacing)}</p><p>Based on your selected goal, not a measure of aptitude. Written descriptions are saved and displayed for review; they are not automatically interpreted.</p><a class="btn" href="/interests/detail">Edit specialization and goals</a></section>'+future_routes.render(d,domain)
