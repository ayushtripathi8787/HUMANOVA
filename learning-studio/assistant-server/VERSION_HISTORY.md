# HUMANOVA v0.7 — Growth, encouragement and evidence

A private, cloud-ready educational prototype. It is not a validated IQ test, a psychological diagnosis, or evidence of improved general intelligence.

## New in v0.7
- Status Window dashboard with respectful, activity-grounded encouragement and a skill focus derived from selected profile fields.
- Four conditional milestones for each of eight career routes (years 1, 2, 3 and 4–5), with potential value and trade-offs. These are planning scenarios, not guaranteed growth, salary forecasts or personalized market research.
- Four curated research/report links with evidence type, finding and limitations. General evidence does not establish a specific custom skill’s economic return. Source updates are manual; no live research retrieval.
- Annual reports calculated from existing unaided electronics quizzes and mixed-context reasoning practice. No fabricated history; data remains separate by activity, and past exercises are not reassigned to a new profession. Counts reflect retained records only; practice scores are not comparable across difficulty or proof of IQ growth.
- No new personal data storage or database migration. Existing login, backups and deployment instructions remain applicable. Cloud deployment is not performed.

## New in v0.6
- Enter a custom branch or sub-specialization, including an unlisted career. Choose the closest related field to select a reasoning template; the custom name is included in the practice context. A custom branch is not automatically classified or validated. Generic domain exercises are used unless a dedicated template exists.
- Optional age in years (18–120), broad region, qualifications, access to equipment or workplace, mentor access, practical exposure, time, budget, target benefit and future route. Age contextualizes eligibility research, never ranks potential or intelligence. This remains a private adult pilot; age is self-reported, not verified, and does not enforce platform-wide age gating.
- All eight broad pathways are shown, with potential income, tangible outputs, better decisions, prerequisites, trade-offs and first steps. Transparent ordering uses declared goals, chosen route and limited resources / workplace access. No earnings forecasts, live job-market lookup, professional qualification decisions or guarantee of results.
- Reported exposure is distinct from demonstrated knowledge. Custom text is displayed and stored, not automatically analyzed; use the intelligence lab for objective reasoning exercises. Domain-specific knowledge assessments remain future work.
- Profile deletion removes these fields; backups already exported retain them. Older v0.5 databases are compatible. Docker deployment remains portable; the cloud deployment has not been performed.

## What works
- After saving a primary career, open **Choose specialization**. Each of the 52 professions has a dedicated branch list. Select career stage, work type, self-reported experience, skill focus and two development goals; optionally describe your actual work, other skills and target project.
- The profile displays a transparent suggested learning sequence, with tailored sequences for six common branches and a general sequence for other branches. The selected primary reasoning goal breaks ties among baseline practice priorities; incorrect baseline samples remain first. Practice uses the active branch/work context, with six branch-specific question families and domain templates for other branches.
- Changing the primary career clears incompatible specialization data; editing the same career retains it. General practice or a different domain overrides the specialization. Old practice forms are rejected after relevant profile changes. Deleting the interest profile also deletes the specialization. Free-text descriptions are not automatically analyzed. Existing v0.4 databases are compatible.
- Suggestions are educational, not professional qualification, personality, aptitude or IQ assessments. This pilot does not yet deliver complete branch-specific courses or automatically assess professional competence.

- Optional career profile with 52 professions across 10 fields, a second career choice, six activity-choice questions and open-text notes.
- Transparent counts of activity choices, separate from declared career and reasoning performance. Ties and sparse answers do not produce a leading field.
- Four reasoning exercise templates adapted to each of 10 fields (40 contextual variants). A learner can choose a different field or general exercises at any time.
- Interest profile editing and deletion; existing cognitive profiles remain compatible. Interest and cognitive profiles are deleted separately; earlier backups retain old data.
- Written interest notes are not automatically classified, and the activity counts are not psychometrically validated career recommendations.
- Six self-report questions with selectable options and optional free-text responses.
- Four objective reasoning samples, with optional explanations and confidence ratings.
- An interpretable rule-based learner model: prioritizes skills with incorrect sample answers; no personality or IQ inference.
- Four follow-up exercises, corrective feedback, and practice history.
- Profile deletion, private notes, existing electronics quizzes, and portable SQLite backup.

Written responses are stored for the learner to review; they are not automatically interpreted or used to train a shared model. The pilot is single-user and intended for consenting adults. Do not share its password with research participants. The questions are original demonstration items, not validated psychometric instruments. There is no automated LLM integration, long-term transfer test, or multi-user research dataset yet.

## Local preview (Windows PowerShell, Python 3.10+)
```powershell
$env:HAI_PASSWORD = Read-Host 'Choose a unique password (16+ characters)'
$env:HAI_SECRET = python -c "import secrets; print(secrets.token_hex(32))"
$env:HAI_SECURE_COOKIE = '0'
python app.py
```
Open http://127.0.0.1:8080, sign in, select **Interests** to set optional preferences, then **Human DNA**. This HTTP preview must stay on localhost. Keep the password and secret securely; use persistent secrets for actual deployment.

## Cloud hosting (Render)
This bundle includes `render.yaml` and a Dockerfile. Create a **private** GitHub repository, commit the source files (not secrets or database files), and create a Blueprint from the repository in Render. Set a strong unique workspace password when prompted. The blueprint proposes a paid starter web service and persistent disk. Verify the current plan, disk availability, pricing and configuration with your host before confirming. Use HTTPS and do not disable secure cookies. The deployment has not been executed or verified on Render.

## Self-hosted Linux server
Install Docker Engine and Compose. Configure DNS for your domain, copy `.env.example` to `.env`, supply your own strong password, generated secret and domain. Run `docker compose up -d --build`. Caddy handles HTTPS with a reachable domain and ports 80/443. Check firewall rules, backups and service health before use. The Compose configuration has not been run in this environment.

## Moving data to another host
Download the SQLite backup using the authenticated Backup page. Stop the destination application before copying the backup into its configured `HAI_DB_PATH` (Docker: `/data/hai.db`), ensuring the volume is writable by UID 10001. Restore into a fresh volume or remove stale WAL/SHM sidecars while the app is stopped. Restart, verify profile and notes, and keep the original backup securely. Never commit databases or credentials. Backups contain plaintext private data; deleting the active profile does not delete older backups. Server-side backup is needed for databases above 50 MB.

## Tests
`python -m unittest test_cloud test_hai test_cognition.CognitiveWebTest.test_learning_profile test_interests.InterestTest.test_interest_flow test_interests.InterestTest.test_neutral_and_ambiguous test_interests.InterestTest.test_context_bank test_career_detail.CareerDetailTest.test_catalog test_career_detail.CareerDetailTest.test_branch_flow test_career_detail.CareerDetailTest.test_other_and_override -v`
17 targeted tests passed in the development environment. Docker builds and live deployment remain untested.

## Research roadmap
1. Have learning-science/psychometrics experts review questions and scoring; build equivalent unseen items and accommodations.
2. Add adult multi-user authentication, participant consent and withdrawal, separate access controls and encrypted storage/backups before recruitment.
3. Separate personal responses from explicitly opted-in research data; do not use raw responses for shared model training by default.
4. Add constrained explanation feedback, curriculum graph, retrieval scheduling and gradually fading hints; keep learners in control.
5. Test learning retention and novel-task transfer after delays, with matched comparison groups and appropriate expert review. Do not report IQ without independently validated assessment.
6. Add optional AI API or self-hosted model adapters only after the core learning loop works.

## Important limitations
No public endpoint is live. This is an early educational prototype, not a production-hardened service. Use synthetic or non-sensitive adult pilot data until privacy, accessibility and security have been independently reviewed.

## v0.8 — Skill Quest / real-world RPG progression

Open **Ascension** in the navigation after signing in. Register a course or playlist, a lesson title, a skill name, material type, optional HTTP(S) URL and an authorized transcript/excerpt or your own notes (12 words minimum, 6,500 characters maximum). Multiple lessons can share one skill and course. The engine extracts frequent keywords and representative sentences, and matches five starter electronics topics (digital logic, Ohm's law, GPIO, binary and frequency) using text keywords. It does not fetch video URLs, verify the source's claims, use an LLM, transcribe audio or establish course completion. General text receives a simple keyword recall question where possible; application questions are only available for supported topics. Topic matching is heuristic and one matched topic is assessed per lesson. English-oriented extraction.

### XP rules

| Stage | XP | Evidence |
|---|---:|---|
| Explore | 5 | Self-reported watching/reading |
| Understand | 10 | Saved explanation, not graded |
| Recall | 10 aided / 20 reported unaided | Answer checked against an accepted answer |
| Apply | 20 aided / 50 reported unaided | Starter topic problem with checked answer |
| Create | 15 | Saved project description, not independently verified |

Each skill begins at level 1, requiring 100 XP to advance. The next level costs 125 XP, then 150 XP, increasing by 25 per level. Overflow carries forward; lifetime XP is retained. Wrong answers do not remove XP. Only one award per stage per lesson. Normalized identical text is deduplicated across lessons; modified content, assistance reports and self-reported work cannot be independently verified. XP is a motivational activity measure, not IQ, certification, or a validated mastery score. The dashboard distinguishes answer-checked XP and shows registered-lesson coverage for each course. No streak or inactivity penalty. Deleting a quest intentionally removes its associated records and XP.

The existing SQLite database is retained and three new tables are created when visiting Ascension. Backups include these tables. Dockerfile includes the new module. No new Python runtime dependencies. This remains a single-user adult pilot; no public cloud deployment or video API is configured. Run `python -m unittest discover -q` for regression tests (existing suites include inherited test cases).

## v0.9 — Learning Path and Skill Investment Engine

Open **Learning paths** from the navigation (or from Ascension). Create a plan for a course you are considering, taking, or have finished. Choose a suggested field or enter a custom set of target competencies. Paste syllabus topic names and independently demonstrated topics, using one exact topic per line. Suggested target lists and hours are editable planning assumptions, not validated professional curricula.

Enter original and completed content hours, playback speed, remaining practice and review hours, the deadline, non-overlapping weekly availability, focused-time preference, remaining fees, additional costs and affordable budget. The planner calculates remaining content time, topic gaps, focused practice time, minimum estimated calendar weeks (including focused-time constraints), and budget fit. It provides course-fit guidance, a growth flowchart, low-cost/balanced/depth-first alternatives and conditional long-term outcomes. One gap group does not mean one paid course. Compare alternative course plans before spending. No automatic price or income forecasting is included.

Register the same course name in Ascension to see existing lesson and checked-application counts. Save revised plans to keep prior estimates visible. Record comparable delayed recall or application test sessions with time slot, duration and self-reported result. With at least three recall records in each of two available focused slots, the highest observed mean is suggested provisionally; this is not proof of optimal study time. The planner does not access calendars, enforce deadlines or infer mastery from XP. Constraints in free text need manual review. There is no live course discovery, automatic syllabus/video retrieval, semantic analysis or independent verification of self-reported study results. Use short distributed sessions, retrieval practice and adequate sleep.

Learning plans and study sessions are stored in the same portable SQLite database and included in database backups. The Dockerfile includes the new module. Existing v0.8 databases can be opened without a destructive migration. The private single-user adult pilot remains cloud-ready but not deployed. Run `python -m unittest discover -q` to test locally.

## v1.0 — Professional Growth Guild (development preview)

Open **Evolution**. Add a job, side business, study role or personal project, with a separate goal, learning-time allowance, budget and resource access. Record achievements, problems, progress and self-reported independent demonstrations. Suggested strengths and gaps are transparent keyword matches, not AI judgments. Review suggested free practice tasks, cross-role overlap and the editable skill prerequisite tree. Delete sensitive entries or a whole role at any time. Do not submit employer confidential material, customer data or credentials. Skill nodes are not professional qualifications; learning status remains self-reported. Existing single-user databases continue to work in legacy mode.

**Optional integrations** (server administrator configures environment variables, never expose API keys to the client):
- `YOUTUBE_API_KEY`: public YouTube video metadata (title, description, ISO duration, caption availability). The material page extracts candidate terms and excerpts automatically from authorized user-supplied notes, syllabus or transcript. It does not retrieve arbitrary transcripts/audio or run semantic AI. See https://developers.google.com/youtube/data/reference/rest/v3/videos/list .
- `ADZUNA_APP_ID`, `ADZUNA_APP_KEY`: on-demand job search, posted dates and provider salary fields; median of the returned non-predicted ranges when available, not personal income estimates or a representative market survey. Country availability and quota depend on provider. See https://developer.adzuna.com/docs/search . Only explicit search text/location goes to the job provider.

**Multi-user pilot:** default remains legacy single-user for safe upgrade. To start fresh multi-user mode, set `HAI_MULTI_USER=1`, `HAI_USERS_DIR=/data/accounts`, strong random `HAI_SECRET` (32+ characters), and HTTPS (`HAI_SECURE_COOKIE=1`). Compose currently also requires a strong `HAI_PASSWORD` even in multi-user mode (unused by that mode). Start Docker Compose, then provision accounts interactively:

```
docker compose up -d --build
docker compose exec app python multiuser.py alice
```

Each account has a separate random-ID database; scrypt password hashing, per-user token signing, session registry/revocation at logout, CSRF and HTTPS cookies. No public sign-up. The old `/data/hai.db` is not automatically imported into any account; an administrator can stop the service and copy a consistent backup into the chosen provisioned workspace's `hai.db` (ensure permissions). Back up the entire `/data` volume securely, including accounts.db and workspaces; store secrets separately. For Render, set HAI_MULTI_USER and HAI_USERS_DIR manually and provision via its service shell, where available. External API keys are optional. For local test only, disable secure cookies and use a loopback listener.

**Limitations:** This is a single-instance multi-user pilot, not security-audited production SaaS. No self-service signup/reset, MFA, per-user API quotas, account deletion UI, encrypted-at-rest database, enterprise SSO or horizontal scaling. Existing global in-process rate limiting is unsuitable for large public services. Administrator can access databases. Do not accept sensitive personal or proprietary workplace information. Provider integrations are mocked in tests, not live verified without credentials. Skill suggestions are heuristic; no full AI video analysis, autonomous financial guidance or guaranteed outcomes. Docker and live hosting require separate deployment testing.

## v1.1 — Visual Rescue

When a learner reports confusion, use **Visual rescue** from the navigation or a skill quest. After two incorrect quest attempts the recommendation becomes more prominent; guided quiz mistakes also link to a visual explanation. Five original 32-second silent, text-and-diagram MP4 clips are packaged (digital logic, Ohm law, GPIO, binary and frequency). The new follow-up checks store correctness separately; no XP is automatically awarded for rewatching or guessing. The existing quest provides application XP. For other concepts, opt in to searching YouTube using only the entered topic; optional `YOUTUBE_API_KEY` enables search and duration lookup (15–240 seconds, up to three results). External suggestions are not vetted for factual quality. Without credentials, the manual search remains available and local videos work without external providers. No private journal is sent. These are not AI-generated videos on demand. `make_microvideos.py` is an optional build utility requiring Pillow, ffmpeg and DejaVu Sans installed on the build system; neither is needed by the runtime. The Docker image includes the generated MP4s. The media endpoint is authenticated and supports single byte ranges. No live provider calls or browser playback tests were performed in the test suite.

## v1.2 — Dynamic Learning Intelligence

Open **NovaLearn** after sign-in (also linked from the visual rescue and skill quest pages). Enter a concept, the point of confusion, and starting difficulty. Five curated lessons (digital logic, Ohm's law, binary, GPIO and frequency) work without a model. Each has an explanation, analogy, animated three-card storyboard, bounded interactive simulator, practical challenge, real-world relevance and four alternate checked questions. After a failed answer the order changes to foreground visual examples; after further failures the prerequisite check comes first. A correct answer schedules the next available question for spaced review (1 day, then 3, then 9, subject to remaining variants). This is a simple heuristic and a finite bank, not a validated adaptive curriculum. The learner can revisit content whenever they want. The studio itself does not award XP or certify mastery; return to the existing quest to demonstrate learning. No streak penalties. Animations respect reduced-motion preferences.

### Optional custom AI tutor

Set `HAI_TUTOR_URL` to the complete administrator-controlled OpenAI-compatible chat completions endpoint, `HAI_TUTOR_MODEL` to an installed/available model, and `HAI_TUTOR_KEY` if required. For Ollama on a trusted private network, an example URL is `http://ollama:11434/v1/chat/completions` **only if** a separately configured Ollama service named `ollama` is reachable by the app. Explicitly set `HAI_TUTOR_ALLOW_HTTP=1` for private HTTP; HTTPS is otherwise required. No model is bundled, and the Compose file does not deploy Ollama. No provider credentials are included. The model provider may incur fees and have its own data retention policy. Use environment secrets rather than committing keys. Each learner must actively request and consent to the remote call; only the entered concept, optional context, chosen difficulty and count of prior unsuccessful answers for that concept are sent. Avoid entering identifying or confidential details. Up to eight requests per user per rolling 24 hours, including failed calls; production quotas and provider-level spend caps are still required. The endpoint is not selected by users; redirects are disabled. Requests are bounded by a 25-second socket timeout and response size limit. No arbitrary generated HTML, JavaScript, shell commands or simulation code is executed.

Generated lessons contain text, examples, a 3-step animated storyboard, a proposed safe practice task and a single provisional exact-answer question. If suitable, the model may propose an illustrative linear or inverse numeric simulation with restricted coefficients and input range. All output is escaped; structure is validated, but factual accuracy is not validated. Custom models and AI answers are not competence evidence and do not grant XP. The built-in written context is retained for the learner, but semantic personalization requires the optional provider. Generated video/audio is not implemented; the earlier visual rescue clips and optional YouTube integration remain available. Delete a studio lesson to delete its local answers and review schedule. Deletion cannot retract data already transmitted to an external provider.

The module uses additional SQLite tables in each existing account database. Existing data and features are preserved. Same deployment files; rebuild the image and restart using `docker compose up -d --build` after backing up persistent data. The AI provider must be configured and separately tested with real credentials. Do not expose the pilot publicly until security, privacy, accessibility, content quality, backup restore and resource limits are independently checked.

### Learning design references
- Spacing and retrieval practice: https://www.nature.com/articles/s44159-022-00089-1
- Meta-analysis of learning techniques: https://www.frontiersin.org/journals/education/articles/10.3389/feduc.2021.581216/full
- Teaching the science of learning (including concrete examples and dual coding): https://pmc.ncbi.nlm.nih.gov/articles/PMC5780548/
- Ollama's API compatibility: https://github.com/ollama/ollama/blob/main/docs/api/openai-compatibility.mdx

These references support the learning strategies, not the effectiveness of this specific prototype. Measure retained knowledge and transfer to unfamiliar tasks against a comparison condition before claiming efficacy.
