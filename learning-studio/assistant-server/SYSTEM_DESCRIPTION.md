# HUMANOVA
## Intelligence for Human Evolution — complete product and technical specification

**Version:** 1.3 development preview  
**Mission:** Help people determine what to learn, why to learn it, when to learn it, how much to invest and how to transform learning into real-world value.  
**Central principle:** Improve the person, not just the output of an AI system. HUMANOVA adapts to the individual while preserving human choice, privacy, curiosity and independence.

## 1. Purpose and positioning

The internet made information accessible; AI made synthesizing information easier. HUMANOVA explores a further transition: widening access to useful human capabilities. Rather than an autonomous replacement for workers, it combines a personal assistant, adaptive learning platform, role-aware career strategist, skill progression tracker and opportunity explorer. Its testable hypothesis is that human-plus-tool performance can exceed either unassisted human or independent AI performance in selected tasks. This has not been demonstrated by the application. It does not promise a high IQ, employment, salary growth, or universal superiority over AI.

## 2. End-to-end user journey

1. Sign in to a private workspace; receive respectful acknowledgement for investing time in development. Choose to use a local guide or configure/consent to an AI provider. Review privacy options.
2. Create an evolving human profile: optional adult age, region, career interests, education, specialization (including custom branches), field access, learning habits, experience, ambitions, time and budget. Preferences are not aptitude or personality diagnoses.
3. Complete short reasoning samples and optional written reflections; identify initial learning questions. Keep self-reported habits, confidence and checked answers separate. The current bank is small and not a psychometric instrument.
4. Add multiple professional identities: employment, study, freelance work, research, entrepreneurship or personal projects. Give each a goal, resource access, time allocation and budget. Journal achievements, problems, progress and self-reported independent demonstrations.
5. Use role and skill evidence to identify improvement candidates. Distinguish possible skill gaps from external dependencies, and ask the learner to verify interpretations. Look for shared skills that could benefit several roles.
6. Explore paths: employment, further qualifications, freelancing, entrepreneurship, product development, research, existing-role improvement and adjacent opportunities. Explain potential monetary and material returns, better decisions, costs, risks and prerequisites. Use current job information only if a configured provider returns it. Do not promise income.
7. Compare courses and resources against known and target competencies. Analyze supplied notes or transcripts and optional video metadata, calculate remaining viewing, practice, review and gap-learning hours, and compare time/cost against the user's constraints. A course can be pursued, replaced, postponed or skipped; additional learning can be targeted modules or projects instead of whole courses.
8. Schedule sustainable study using available slots, role deadlines and recorded outcomes. Separate suitable safe-passenger lecture time from focused practice. Keep time for sleep and essential responsibilities. The current scheduler offers estimates and slot suggestions, not automatic calendar bookings.
9. Learn through Isekai-inspired quests. Passive study earns small activity XP, independent checked answers earn more, and documented projects are labeled self-reported. Each skill has separate cumulative XP, a level threshold and carryover. No IQ or credential follows from points.
10. If the learner struggles, switch to a simple explanation, analogy, visual storyboard, short video, bounded simulation, practical challenge or prerequisite check. Reassess using a different question. For a new topic, optionally ask the configured model to draft a lesson; AI-generated content needs factual verification.
11. Revisit earlier concepts through scheduled retrieval. Surface due review dates and compare recorded outcomes across sessions. Do not infer general intelligence or an individual's precise forgetting curve from a small question bank.
12. Apply skills to independent practical work. Combine existing skills into interdisciplinary ideas. Record the result and curate a private portfolio. Explore opportunities where available; review required qualifications and commercial validation.
13. Use the central assistant throughout. Ask questions, retrieve explicitly saved notes, log results with confirmation, compare decisions and see daily/weekly briefings. Update goals and learning routes as circumstances change. Return to independent challenges without AI.
14. Over months and years, compare actual accomplishments, time spent, retention and real-world value with the proposed 1–5 year scenarios. Progress is a continuous learning loop, not a fixed personality classification.

## 3. Central assistant and modes

The authenticated assistant at `/assistant` is the navigation and conversation hub, accessible from every signed-in page. It presents a status dashboard, on-demand briefing, conversation, tools, notes and professional-journal forms. Local mode uses transparent keywords and saved summaries; it is not a language model. Optional AI mode offers open-ended dialogue, with nine mode labels passed as context to the model (not nine independent trained models or autonomous agents):

| Mode | Intended responsibility |
|---|---|
| Companion | Support reflection and self-directed development |
| Teacher | Explain concepts, identify confusion and guide independent practice |
| Mentor | Discuss professional achievements and improvement priorities |
| Strategist | Compare career, course, product and study paths |
| Researcher | Analyze supplied material and distinguish evidence from uncertainty |
| Analyst | Interpret role summaries and explore obstacles |
| Quest Master | Guide skill quests and learning goals |
| Scheduler | Help choose realistic study allocations and next steps |
| Innovation Partner | Explore interdisciplinary projects and validation |

The AI receives the current request, and optionally a bounded workspace summary and recent conversation. It does not automatically browse or use tools. Local navigation points to the existing tools; actual writes occur only through explicit user-confirmed forms. The assistant cannot purchase courses, send messages, place trades, change account settings or execute generated code. Model output is escaped plain text. No raw survey free text or notes are included automatically; copied chat text may be transmitted if history is opted in. This is bounded human-controlled orchestration, not an always-running background agent.

## 4. Feature inventory and current boundaries

| Engine | v1.3 functionality | Remaining work |
|---|---|---|
| Human understanding | Choice and optional text surveys; short checked reasoning samples; age/context/resource fields | Validated larger assessment bank; consented semantic analysis of written answers |
| Career intelligence | 52 professions, 280 predefined specializations, editable custom branches and related domain selection | Deeper tailored competency maps for arbitrary fields and multiple career contexts |
| Evolution | Multiple roles, journal events, heuristic strengths/gaps, editable prerequisite nodes and assistant summary | Semantic root-cause analysis, user correction, stronger evidence grading and optimized cross-role scheduling |
| Future opportunity | Eight broad routes, trade-offs, practical benefits and multi-year scenarios | Comprehensive current regional opportunity and market research; business/grant data |
| Job intelligence | Optional Adzuna searches and returned salary-range sample analysis | Live credential verification; broader provider and region coverage; no guaranteed salary predictions |
| Course and video intelligence | Supplied notes/syllabuses/transcripts, term extraction, optional YouTube metadata and duration-filtered search | Authorized automated transcript/audio retrieval and semantic syllabus/video analysis; factual/source quality verification |
| Learning path and investment | Course suitability, remaining topic and effort estimates, time/budget checks, study-slot records, alternate routes | Live course catalog comparison, optimized timetable, deadline/calendar integration, individualized forecasts |
| Skill quest | XP for evidence tiers, cumulative and per-level progress, carryover, duplicate lesson-stage checks | Large verified question banks, complex independent projects, validated ranks and anti-gaming controls beyond existing checks |
| Dynamic skill tree | Editable acyclic prerequisite relationships and journal-derived skill candidates | General automatically validated prerequisite graph, mastery-based unlocks |
| Visual rescue | Five silent 32-second educational MP4 clips, optional short-video search, comprehension check | Full coverage, narration, automatic quality review and personalized generated video |
| NovaLearn | Five curated concept simulations, animations, alternative questions, contextual tutor with validated data format and restricted linear/inverse simulations | Rich arbitrary-topic simulations, pedagogical quality review, generated audio/video, larger question bank |
| Retention | Scheduled review dates and assistant links; practice counts | Calibrated per-concept forgetting model and long-term delayed transfer tests |
| Fusion | Five keyword-based interdisciplinary project patterns from roles and skills | General knowledge graph, semantic concept relationships, validation of novel ideas and prerequisites |
| Portfolio | User selects journal achievements and exports plain text; private and self-reported | Independently verified evidence, assessor workflows, artifact attachments, opt-in publication |
| Future decisions | Two-route comparison of user estimates, cost, available time, benefits and risks | Uncertainty scenarios, richer decision trees, evidence-backed projections; no regulated financial advice |
| Human vs AI challenge | Existing manual human/AI/augmented electronics comparison | Automatic fair benchmark, parallel test forms, blinding, larger domain-specific transfer trials |
| Growth and confidence | Grounded encouragement, curated research, progress reports, 1–5 year scenarios, on-demand weekly assistant reports | Larger evidence library and review process, longitudinal evaluation, scheduled opt-in delivery |
| Memory and conversation | Searchable notes, saved chat (200-message cap), optional contextual AI, explicit save/delete controls | Semantic retrieval, granular conversational memory editing, provider privacy management |
| Voice and UI | Browser dictation/read-aloud, English/Hindi recognition options, animated avatar, responsive dark dashboard and persistent assistant link | Browser compatibility/voice quality testing, reliable Hinglish, full hands-free dialogue, wake word, unified mobile UX |
| Cloud | Portable WSGI app, SQLite, Docker files, private admin-created accounts, CSRF, session revocation in multi-user mode, backups | Live deployment, production audit, MFA, self-service account management, encrypted storage, robust quotas and scalable database |
| Real-world perception | Concept only | Camera and wearable interfaces, privacy/consent, hardware safety and independent validation |

## 5. Learning and reward model

Activity XP and demonstrated understanding are separate. Current quest awards include +5 exposure, +10 reflection, +10 assisted recall / +20 independent recall, +20 assisted application / +50 independent application, +15 documented self-reported project. See `skill_quest.py` for implemented logic and eligibility. A level starts at 1 with threshold 100 XP and increases by 25 per level. Overflow carries forward; lifetime XP is preserved. For example 110 earned XP gives Level 2 with 10/125 XP. A high activity level is not proof of independent expertise. Higher-level evidence-based ranks and skill unlocks are a research goal. Avoid compulsory streaks, paid shortcuts, shame or competitive leaderboards that distort learning.

The studio has a finite question bank and simple review intervals. A failed answer foregrounds another teaching modality or prerequisite; a successful answer can schedule the next available review. AI-generated answers and simulations are provisional, and do not automatically grant XP. Encourage independent prediction, explanation, correction and application to unfamiliar tasks. Repeated errors should lead to diagnosis and a manageable change in approach, not pressure.

## 6. Real-world value and measurement

For each learning route, distinguish resources (fees, tools, access, time), capability (what the person can independently demonstrate), tangible outputs (portfolio, prototypes, products), potential economic value (employment, services, business), and better decision quality. Compare alternatives with the same currency and available time; keep essential expenses protected. Long-term outcomes are conditional. A high-value course may be worth temporary investment, but a costly course can be a poor choice; use free alternatives where suitable and reassess actual outcomes.

Evaluation should compare unaided humans, AI alone and augmented humans using equivalent difficulty, explicit tool access, consistent scoring and unfamiliar transfer tasks. Measure independent accuracy, time, retention after delay, error correction, practical artifacts, cost and user control. Use separate results for different domains and task difficulty. Do not claim IQ change, general superiority, psychological diagnosis or causal career effects from these prototype data. With consenting adults, a future controlled pilot should predefine outcome measures, collect minimal information and include an appropriate comparison group.

## 7. Technical model and data flow

This is an application architecture, **not a newly trained AI model**. The reasoning layer can be local deterministic logic or an administrator-configured OpenAI-compatible chat model. AI is a replaceable provider, not the source of truth for recorded evidence.

```
Phone / tablet / desktop browser
        | HTTPS (production reverse proxy)
        v
Authentication + session/CSRF checks
        |
        v
NOVA ---- user-confirmed forms ---- Role journal / notes
        |                 |                       |
        +--- local routing + structured summaries -+
        |                 |                       |
        |          learning path / skill quests / dynamic studio
        |                 |                       |
        +---- opt-in bounded model request         |
        |         -> configured AI provider        |
        |         <- unverified escaped text       |
        v                                         v
Private workspace SQLite databases -- backup/export
        |
        +--- explicit YouTube / job provider requests (optional)
```

`app.py` is the WSGI application, HTML routing, auth and security middleware. `assistant.py` implements chat, summary, memory/role actions, voice script, briefing, fusion, decision and portfolio features. `hai.py` maintains notes and quiz records. `cognition.py`, `interests.py`, `career_detail.py` and `future_routes.py` handle onboarding and routes. `career_coach.py`, `learning_path.py`, `growth.py`, `skill_quest.py`, `video_rescue.py`, `dynamic_learning.py` and `integrations.py` cover role analysis, course plans, growth reports, XP, teaching, video and external APIs. `multiuser.py` provisions accounts and per-account databases. `wsgi.py`, Dockerfile, compose.yaml, Caddyfile and render.yaml define deployment. The current runtime uses Python standard library plus Gunicorn in production containers. Model weights, speech services and external datasets are not bundled.

Per-account tables store notes, survey profiles, checked reasoning results, course plans, study sessions, role events, skills/prerequisites, quest events/attempts, dynamic lessons/reviews, chat and selected portfolio references. Existing tables remain in place; new tables are created on demand. User data is isolated by database in multi-user mode. Administrators can access stored data; data is not encrypted at rest by this application. Exports may include sensitive records. Cloud storage is finite and may incur costs. A consistent SQLite snapshot and persistent volume support migration to another Docker host; enterprise scaling requires design and testing.

## 8. Privacy, safety and control

The private pilot is intended for consenting adults; optional age is contextual, not a measure of potential, and age is not verified. Do not use it with minors until suitable child-specific safeguards, consent and privacy processes are developed. Do not upload confidential material, credentials or personal information about others. Explicit remote consent, optional summary/history sharing, a summary preview, separate private memory, chat clearing and data exports are available. Deleting local content cannot retract exported copies or remote data. Deleting a note does not erase a chat copy; clear chat if necessary. AI output is treated as untrusted, not executable. No model-driven database mutations, background activity, purchases or publishing. No hidden research sharing; a future research program requires separate informed consent and ethics review. The app is not a medical, psychological, legal or financial professional service.

## 9. Deployment and validation checkpoints

1. Run locally and test the full onboarding-to-quest journey. Review the data and choose one role with a measurable objective.
2. Configure an optional compatible model, test with real credentials and compare generated lessons against trusted references. Validate safe voice behavior on supported browsers. Review YouTube and Adzuna terms, quotas and accuracy before using live APIs.
3. Build Docker image, verify persistent storage, configure HTTPS, strong secrets, backup/restore, rate limits and administrator account provisioning. Complete independent security/accessibility/privacy review before public exposure.
4. Pilot with consenting adults from diverse professions, using small realistic goals and independent transfer tasks; assess actual learning benefit, friction and costs. Do not expand scope just to increase feature count.
5. Improve semantic reasoning, authorized video understanding, validated curricula, knowledge graph, robust learning schedules, fair benchmarking and portfolio verification based on findings.
6. Add optional notification and calendar integrations, larger-scale deployment and stronger user control. Consider generated video, advanced simulations, camera/wearable assistance only after validation and privacy safeguards.

The released source has 163 passing unittest executions and JavaScript syntax checks. Integration responses are mocked in tests; live service, browser speech, container deployment, production security and learning efficacy are not yet validated. Existing test cleanup warnings remain. No live cloud URL or server account was created. See README.md for startup and deployment.

## 10. Final vision

HUMANOVA is intended as a human development operating system: a single assistant and evolving learner profile that unite curiosity, career context, skill progression, practical creation and informed choices. The best indicator of success is not engagement, XP or dependence on the assistant. It is the human's ability to understand, decide and accomplish useful things with progressively less help where independent competence is the goal.
