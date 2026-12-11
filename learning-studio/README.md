# HUMANOVA Learning Studio

The browser studio opens with “What are you curious about?” Learners can draw a question, keep a notebook, build skill quests, plan a course, and explore the concept library. The published browser edition uses the v1.2 learning engine and the redesigned welcome page.

The [v1.3 Unified Human Development Assistant](assistant-server/README.md) is the full Python server distribution, including its guided assistant, voice controls, tests and Docker configuration. Its [system description](assistant-server/SYSTEM_DESCRIPTION.md) covers the model and its limitations.

## Run the browser studio locally

Use Python 3.10+ and Node.js 22+. Run these commands in the learning-studio directory. The first command downloads the pinned browser runtime and checks the package hashes.

```sh
python scripts/setup_runtime.py
python scripts/build.py
npm test
npm run dev
```

Open [the local preview](http://127.0.0.1:5173). It uses an in-memory workspace for testing. Restarting the preview clears its saved progress. Run the preview on a trusted local machine.

## Hosted edition

The cloud Worker uses the hosting platform’s authenticated user identity and a private object storage binding named `BUCKET`. For your own deployment, supply your own project ID in `.openai/hosting.json` and configure owner sign-in before publishing. The build writes the Worker and browser assets to `dist/`.
