# Shlok Patel

CS + FinTech at Northeastern · Incoming Software Engineer Co-op at Travelers (Jan 2027) · Boston

[shlokpatel.tech](https://www.shlokpatel.tech) · [LinkedIn](https://www.linkedin.com/in/-shlokpatel) · [patel.s15@northeastern.edu](mailto:patel.s15@northeastern.edu) · Resume on request

Mostly backend and infrastructure, plus applied ML. Below are a few things I built and the decisions that mattered in each.

---

## Selected work

### [NUHire](https://github.com/Oasis-NEU/NUHire): AI resume screening for a classroom hiring simulation

*I lead the screener on a 10-engineer team. The simulation pilots in Northeastern's CS1210 in Spring 2027.*

- **Privacy as a type, not a convention.** Student resumes carry real contact details, and the screener calls an external model. Resume text can only reach Gemini as `StrippedText`, a type branded with an unexported `unique symbol`. The redaction step is the only code that can create one, and there is a single call path, so sending raw text to the model is a compile error rather than a code-review catch. Zero contact details leaked across 8 resume layouts.
- **One upload could freeze a whole class.** Four contact-matching regexes backtracked quadratically, and Node runs on one thread, so a single bad 200 KB resume blocked the event loop and every student's socket with it for 81 s. I anchored each pattern to the start of a run and capped how far link-rejoining reads, which brought the worst case to 26 ms.
- **Scoring that survives an outage.** Rankings come from deterministic, in-process keyword matching, and Gemini only writes the explanation. If the API fails mid-class, students still get scores. The team adopted this design from my decision doc.

`TypeScript` `Next.js` `Express` `Socket.IO` `MySQL` `Keycloak` `Docker` `Gemini API`

### [LevelEdge](https://leveledge.vercel.app): price-level forecasting and research platform

*Co-maintained. I rebuilt the forecaster and built the AWS scan, the forecast ledger and the strategy scoring.*

- **Forecaster v2.** Each target gets one calibrated distribution with volatility scaling and Student-t tails. Error (Brier) fell from 0.185 to 0.126 on 4,800 held-out forecasts, and time per case from 3.7 s to 2.0 s. Against a plain Gaussian random walk the gain is a more modest 7%, and that is the number I'd defend. An optional XGBoost layer has to beat the base model on a held-out fold to ship. So far it ties, so it stays off.
- **Event-driven daily scan.** EventBridge Scheduler queues 100 stocks and ETFs into SQS after every weekday close, 5 Lambda workers fan out the forecasts, and results land in DynamoDB. A run takes about 5 minutes on roughly 10% of the Lambda free tier.
- **A track record that can't be edited after the fact.** Every forecast is hash-chained and timestamped by an outside authority before its outcome exists, so anyone can check that nothing was backfilled. Research and paper trading only.

`Python` `XGBoost` `AWS Lambda` `SQS` `EventBridge` `DynamoDB` `Vercel`

### [PhishAware](https://phish-aware.tech): adaptive phishing training

*3-person team. I owned the AWS infrastructure and the ML.*

- **Production on one small box.** One AWS CDK stack provisions a 2 GB Graviton EC2 instance in under 3 minutes. It runs Docker Compose with the Next.js app, the FastAPI model service and Caddy for TLS. Secrets live in SSM Parameter Store and the model in S3, access is through Session Manager with no SSH, and there's no NAT gateway, which saves about $32 a month. The whole stack uses 631 MB of RAM.
- **Choosing the model the server could hold.** A random forest was 293 MB or more, slightly less accurate, and its full search was killed for running out of memory on a 6 GB build machine. A histogram gradient-boosting model scores awareness within ±5 points 85% of the time on 20K held-out records, at 3.3 MB, 89× smaller.
- **LLM-generated attacks.** Groq generates role-specific phishing across 8 persuasion tactics, with Gemini as the failover.

`TypeScript` `Next.js` `FastAPI` `MongoDB` `AWS CDK` `EC2` `SSM` `S3` `Docker` `Caddy` `Groq/Gemini API`

### [SGA Website](https://github.com/SGAOperations/website-development): Next.js and Puck CMS for Northeastern's Student Government Association

*Lead Software Engineer on a 9-engineer team. The CMS replaces SGA's 139-page Squarespace site, which serves 15,000+ undergraduates.*

- **Code review and delivery.** I'm the team's top reviewer and merger, landing work from 6 teammates. Two features, path revalidation and document folders, had been stuck for 7+ months. I fixed what blocked them (lockfile drift, path validation, folder duplication, keyboard actions and the move dialog) and shipped both. I also fixed the editor's keyboard shortcuts, which had double undo and broken text editing.
- **[WCAG 2.2 AA accessibility layer](https://github.com/SGAOperations/website-development/pull/165).** A 47-file change across the editor:
  - named icon buttons and links, and a page title
  - contrast moved onto theme tokens
  - 24 px minimum touch targets (WCAG 2.5.8)
  - keyboard-only block editing: Alt+Shift+↑/↓ moves blocks, and screen readers hear each change through a live region

  It takes axe-core violations on the editor from 21 to 0.
- **Pre-publish accessibility checker.** A pure function over the Puck page tree checks titles, alt text, heading order, vague link text and contrast. Contrast is measured against the real background, computed from design tokens with WCAG's luminance formula (4.5:1 for body text, 3:1 for large text). On SGA's real pages it caught 8 photos with no description, which axe-core reads as decorative and skips. Editors confirm before they publish a page with errors.
- **Planning and hardening.** I wrote the team's Supabase-to-Neon database migration assessment, which costs two paths and six risks, and audited the app's security and dependencies.

`TypeScript` `Next.js` `React` `Puck` `Prisma` `PostgreSQL` `Supabase` `axe-core` `Vitest`

### [Derivative Hedging via RL](https://github.com/shlok-p07/Reinforcement-Learning---Derivative-Hedging): can reinforcement learning out-hedge the classics?

- **The setup.** 6 strategies × 4 market regimes × 450 seeds, for 10,800 episodes on 1,205 SPY windows, with every comparison tested by a 10,000-resample paired bootstrap.
- **The answer was no.** PPO matched delta hedging on cost and carried worse tail risk. The decades-old Whalley-Wilmott band cut trades by 65–87%.
- **The reward function got gamed.** A CVaR-reward agent appeared to win by quietly taking a directional bet. I caught it with a drift ablation.

`Python` `PyTorch` `Stable-Baselines3` `NumPy`

---

## Smaller things that shipped

- **Lab check-in app** (Flask, SQLite), used by 150+ students. QR codes are HMAC-signed and rotate every 30 s, check-in windows run on the server clock, each email is locked to one phone, and rate limits are sized for a full classroom sharing one campus IP.
- **[Aether](https://aether-ten-xi.vercel.app)** (TypeScript), a free music app whose home page is built from your own listening.

## Research

- **Parkinson's detection from phone sensors** (NU Intelligent Automation and IoT Research Group, Prof. Sarita Singh). I removed a 25.7-year age confound by 1:1 age-matching 850 subjects. I built a leakage-proof evaluation with grouped CV, a locked test set and DeLong tests, and compared 6 ways to fuse voice, tapping and gait. Fusion reached a held-out AUROC of 0.774 vs. 0.720, which is not significant yet (p = 0.08), and I report it that way. I'm now writing this up as a paper and extending the multimodal approach.
- **Posters:** first-authored a WiCyS 2027 poster on LLM-generated phishing training, and co-authored a SIGCSE TS 2027 poster on AI coding tools in CS education.

---

## Toolbox

| | |
|---|---|
| **Languages** | Python, TypeScript, JavaScript, Java, SQL, C++, HTML/CSS |
| **Backend** | Node.js, Express, FastAPI, Flask, Socket.IO, REST APIs, Keycloak (OIDC) |
| **Frontend** | React, Next.js, Tailwind CSS, Streamlit |
| **Data & ML** | PyTorch, scikit-learn, XGBoost, PyMC, Stable-Baselines3, Pandas, NumPy |
| **Databases** | PostgreSQL, MySQL, MongoDB, DynamoDB, SQLite, Prisma, Supabase, Firebase |
| **Cloud & Infra** | AWS (EC2, Lambda, SQS, EventBridge, DynamoDB, S3, SSM, CDK), Docker, Caddy, Vercel, GitHub Actions |
| **AI** | Gemini API, Groq API, Claude Code |
