# Shlok Patel

CS + FinTech at Northeastern · Incoming Software Engineer Co-op at Travelers (Jan 2027) · Boston

[shlokpatel.tech](https://www.shlokpatel.tech) · [LinkedIn](https://www.linkedin.com/in/-shlokpatel) · [patel.s15@northeastern.edu](mailto:patel.s15@northeastern.edu) · [Resume](https://www.shlokpatel.tech/Shlok_Patel_Resume.pdf)

Mostly backend and infrastructure, plus applied ML. I measure against a baseline and report the result, including when it's no.

| Project | What it is | The number |
|---|---|---|
| [NUHire](https://github.com/Oasis-NEU/NUHire) | AI resume screening for a classroom hiring simulation. I lead the screener on a 10-engineer team. | One bad upload froze every student's socket for 81 s; worst case is now 26 ms. Raw resume text reaching the model is a compile error. |
| [LevelEdge](https://github.com/krish1patel/LevelEdge) | Price-level forecasting with a hash-chained, tamper-evident track record (co-maintained). | Brier 0.185 → 0.126 on 4,800 held-out forecasts. 7% better than a random walk, and that's the number I'd defend. |
| [PhishAware](https://github.com/shlok-p07/Phish-Aware) | Adaptive phishing training on one 2 GB Graviton instance, provisioned with AWS CDK. | Model shrunk 293 MB → 3.3 MB, within ±5 points 85% of the time on 20K held-out records. [Live](https://phish-aware.tech). |
| [SGA Website](https://github.com/SGAOperations/website-development) | CMS replacing Student Government's 139-page Squarespace site. Lead engineer on a 9-engineer team. | axe-core violations 21 → 0 ([PR #165](https://github.com/SGAOperations/website-development/pull/165)). |
| [RL Hedging](https://github.com/shlok-p07/Reinforcement-Learning---Derivative-Hedging) | Can reinforcement learning out-hedge the classics? | No. Over 10,800 episodes PPO matched delta hedging on cost with worse tail risk, and I caught a CVaR agent gaming its reward. |

**Research:** Parkinson's detection from phone sensors. Multimodal fusion reached a held-out AUROC of 0.774 vs 0.720, not yet significant (p = 0.08), and I report it that way. Posters at WiCyS 2027 (first author) and SIGCSE TS 2027.

**Also shipped:** a QR lab check-in app used by 150+ students · [Aether](https://aether-ten-xi.vercel.app), a music app built from your own listening.

The decisions, trade-offs and what broke in each are on [shlokpatel.tech](https://www.shlokpatel.tech).
