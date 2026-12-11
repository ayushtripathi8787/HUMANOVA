# HUMANOVA v1.3 — Unified Human Development Assistant

**Intelligence for Human Evolution** is a portable, cloud-ready development platform designed to improve a person's independent capabilities rather than replace their thinking. This is a private adult development preview, not a clinically validated assessment, a finished production service, or a newly trained foundation model.

- Start with the [complete system description](SYSTEM_DESCRIPTION.md), including the end-to-end product flow, architecture, capabilities, boundaries and roadmap.
- See [version history](VERSION_HISTORY.md) for the original module descriptions and research references. Earlier version-specific limitations are historical; the v1.3 status in SYSTEM_DESCRIPTION.md takes precedence.

## Run locally (Windows PowerShell, Python 3.10+)

Open the `learning-studio/assistant-server` folder in PowerShell, then run:

```powershell
$env:HAI_PASSWORD = Read-Host 'Choose a unique password (16+ characters)'
$env:HAI_SECRET = python -c "import secrets; print(secrets.token_hex(32))"
$env:HAI_SECURE_COOKIE = '0'
python app.py
```

Open http://127.0.0.1:8080, sign in, and open **NOVA**. Choose Interests and Human DNA for onboarding. Add roles in Evolution, record achievements and problems, and use Learning paths / Ascension for a first plan. Local mode works without any API keys. This HTTP server is bound to localhost; do not expose it directly to the public internet. Keep a stable secret in a secure location if you want to preserve sessions across restarts. Run `python -m unittest discover -q` to test the code.

## Configure conversational AI (optional)

HUMANOVA uses a common OpenAI-compatible chat-completions interface for both its conversation and dynamic learning studio. No model weights or API keys are included. Configure an available model with a compatible provider:

```powershell
$env:HAI_TUTOR_URL = 'https://YOUR-PROVIDER/v1/chat/completions'
$env:HAI_TUTOR_MODEL = 'YOUR-MODEL-ID'
$env:HAI_TUTOR_KEY = Read-Host 'Provider API key'
```

Replace the placeholders with the actual provider's values before starting the application. For a separately installed Ollama server reachable on localhost, use `http://127.0.0.1:11434/v1/chat/completions`, set the model to one you have installed, and explicitly set `HAI_TUTOR_ALLOW_HTTP=1`. Docker localhost is inside the container; a separate private-network model service is needed for a containerized deployment. Neither Ollama nor model weights are bundled. Do not expose Ollama publicly. Provider APIs may charge fees. The provider must be tested with real credentials.

In the assistant choose **Configured AI tutor**, select a mode, and check consent. The current message is sent only after consent; the workspace summary and up to eight recent messages are separate opt-ins. Preview the summary before sending. The summary contains career, roles and goals, skill tags/XP, planning information, baseline item results and due review topics. Chat context can contain sensitive text if you choose to share it. Never enter passwords, confidential employer/customer data or personal information about others. AI responses are unverified text and have no ability to execute commands or change databases. The server enforces separate eight-request rolling daily limits for chat and dynamic tutor per workspace, but this is not a production spend-control system.

Voice: use the Voice and remote privacy options in the assistant. Explicit dictation and read-aloud use the browser's speech API, not HUMANOVA speech servers. English and Hindi recognition options are provided, with a Hindi mode that may handle some Hinglish; accuracy, device support and service availability vary. Browser speech providers may process audio externally. No wake word, continuous listening, streaming voice conversation or guaranteed offline voice is included. Review dictated text before sending.

## Deploy on cloud or own server

This package includes a Dockerfile, Compose configuration, Caddy reverse proxy and Render blueprint. It is not yet hosted. Docker itself was unavailable in the development environment, so image builds, TLS and live cloud deployment still require verification.

**Cloud pilot (Render or another Docker host):** connect your source repository (keep secrets and databases outside Git), create a Docker service or use the included Render blueprint, attach persistent storage at `/data`, configure strong secrets, and set HTTPS cookies. The included Render blueprint proposes a paid starter plan and persistent disk; confirm the provider's current charges, limits, shell availability and backup options before deployment. Keep the service private until independent security and privacy checks pass. Configure model, YouTube and job provider keys only if required. Render has not been connected or deployed by this package.

**Own server:** copy `.env.example` to `.env`, replace placeholders with strong secrets, specify a domain that resolves to the server, and set optional provider credentials. Open 80/443 for Caddy and restrict administration access. With Docker Compose installed:

```sh
docker compose up -d --build
docker compose exec app python multiuser.py alice
```

The example environment enables admin-provisioned multi-user mode. Each user has a separate SQLite database. Default app behavior without `HAI_MULTI_USER=1` is legacy single-user mode; there is no public signup. Use strong administrator-provisioned passwords. The app is behind Caddy; do not separately publish its internal HTTP port. Back up the entire `/data` volume (including accounts database and per-user workspaces), secrets separately, and test recovery on a separate server. To migrate, stop writes, create consistent backups, move the data volume to the new host, configure the same environment and start the same image. A legacy single-user database is not automatically imported into a new account. See VERSION_HISTORY.md for that migration procedure. SQLite suits the current single-instance pilot; a later PostgreSQL migration is planned for large deployments.

## Release status

- Unified chat, local guide, optional contextual LLM, nine conversational modes, user-controlled memory and journal actions, daily briefing, seven-day report, due review links, skill fusion suggestions, decision comparison and selected portfolio export.
- Existing course planner, role journal, skill XP and trees, educational assessments, five video clips, five dynamic simulation topics, optional custom lessons and external metadata/job integrations are retained.
- 163 unittest executions passed; JavaScript syntax checked with Node. Provider tests use mocks; browser voice and live provider behavior were not tested. Existing test database cleanup warnings remain. No live deployment, Docker build, independent security audit or effectiveness trial has been performed.
- Users can clear assistant conversation independently of notes and journal records. A copied note can remain in a chat transcript until chat is cleared; earlier exported backups and external provider submissions are not revoked by local deletion. Portfolio export is self-reported evidence, never certification.
