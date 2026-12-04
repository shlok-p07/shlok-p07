# Shlok Patel

Backend, cloud and ML systems, mostly for finance. CS + FinTech at Northeastern · software engineering co-op at Travelers from January 2027.

[shlokpatel.tech](https://www.shlokpatel.tech) · [Resume](https://www.shlokpatel.tech/Shlok_Patel_Resume.pdf) · [LinkedIn](https://www.linkedin.com/in/-shlokpatel) · [patel.s15@northeastern.edu](mailto:patel.s15@northeastern.edu)

| Project | What it does | How it's built |
| --- | --- | --- |
| **[LevelEdge](https://github.com/krish1patel/LevelEdge)**<br>[Live](https://leveledge.vercel.app)&nbsp;·&nbsp;[Ledger](https://github.com/krish1patel/LevelEdge/blob/main/docs/forecast-ledger.md) | Calibrated forecasts of whether a price closes above a level, each committed to a public ledger before its outcome exists. *I rebuilt the forecaster and built the daily market scan.* | XGBoost forecaster · SHA-256 hash chain with RFC 3161 timestamps · EventBridge → SQS → Lambda workers → DynamoDB · FastAPI on Lambda, React on Vercel |
| **[PhishAware](https://github.com/shlok-p07/Phish-Aware)**<br>[Live](https://phish-aware.tech) | Phishing training written for each learner's role and graded on the cues they miss. *I own the infrastructure and the model.* | The whole stack as one AWS CDK stack on a Graviton EC2 instance · Docker Compose behind Caddy · gradient-boosting model served by FastAPI · Groq with Gemini failover · OIDC + PKCE single sign-on |
| **[NUHire](https://github.com/Oasis-NEU/NUHire)** | A live hiring simulation for Northeastern's Intro to Co-op course. *I lead the AI resume screener.* | Redacted text is its own branded TypeScript type, so sending a raw resume to Gemini is a compile error · scoring degrades gracefully when the model is down · Next.js · Express · Socket.IO · MySQL with Prisma · Keycloak |
| **[SGA Website](https://github.com/SGAOperations/website-development)** | The CMS replacing Student Government's Squarespace site. *Lead engineer; I built the editor's [accessibility layer](https://github.com/SGAOperations/website-development/pull/165).* | Next.js with the Puck editor · Prisma on PostgreSQL · Supabase auth · axe-core WCAG 2.2 AA checks · a pre-publish checker for alt text, headings and contrast |
| **[NURateOn](https://github.com/Oasis-NEU/NuRateOn)**<br>[Live](https://nu-dining.vercel.app) | Live menus, hours and dish rankings for Northeastern's dining halls. *Lead author and maintainer.* | Four-source fallback: live API, scraper cache, on-device copy, bundled schedule · Firestore security rules tested on the emulator · React + Vite |
| **[RL Hedging](https://github.com/shlok-p07/Reinforcement-Learning---Derivative-Hedging)**<br>[Dashboard](https://reinforcementlearning-terminal.streamlit.app/) | Does reinforcement learning out-hedge delta hedging? It doesn't, and the README shows why. | PPO and SAC (Stable-Baselines3, PyTorch) in a Gymnasium environment · paired-bootstrap significance tests · Whalley-Wilmott benchmark |

**Research:** detecting Parkinson's from phone sensors by fusing voice, tapping and gait, evaluated with subject-grouped cross-validation and DeLong tests (PyTorch, librosa, Praat). Posters accepted at WiCyS 2027 and SIGCSE TS 2027.

**Also built:** Rainfall Learning's collaborative IDE (Yjs CRDTs, private) · Bayesian prospect-placement models for the Boston Bruins (PyMC, private under NDA) · a lab check-in app with rotating HMAC-signed QR codes · [ShlokOS](https://www.shlokpatel.tech), this portfolio as a desktop OS with an axe-core audit in CI · [Aether](https://aether-ten-xi.vercel.app), a music app built from your own listening.

**Languages:** Python · TypeScript · JavaScript · Java · SQL · C++ · HTML/CSS  
**Infrastructure:** AWS (CDK, Lambda, SQS, EventBridge, DynamoDB, EC2, S3, SSM) · Docker · GitHub Actions · Vercel
