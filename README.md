<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.svg">
  <img alt="Shlok Patel, software engineer: backend, cloud and applied ML. Northeastern, CS and FinTech, class of 2029. Software engineering co-op at Travelers from January 2027. Open to Summer 2027 internships. shlokpatel.tech" src="assets/header-light.svg" width="100%">
</picture>

[Portfolio](https://www.shlokpatel.tech) · [Resume](https://www.shlokpatel.tech/Shlok_Patel_Resume.pdf) · [LinkedIn](https://www.linkedin.com/in/-shlokpatel) · [patel.s15@northeastern.edu](mailto:patel.s15@northeastern.edu)

### What my code promises, and the line that keeps the promise

- **A forecast counts only if it was on record before the close it predicts.** [LevelEdge](https://github.com/krish1patel/LevelEdge) hash-chains every forecast, and an outside authority timestamps the chain after each batch (RFC 3161), so nobody, us included, can backdate or edit one. [Ledger spec ↗](https://github.com/krish1patel/LevelEdge/blob/fe5488afd57870e61971b521f9bcaf8b81be64ac/docs/forecast-ledger.md?plain=1#L34-L36)
- **A raw resume can't reach the model.** [NUHire](https://github.com/Oasis-NEU/NUHire)'s Gemini client only accepts `StrippedText`, a branded type that only the redactor can make, so the mistake doesn't compile. [gemini.ts ↗](https://github.com/Oasis-NEU/NUHire/blob/cfdffd4670c8d02c070e1f4a05649b9c0a792d25/api/src/config/gemini.ts#L3-L12)
- **The training server has no SSH port.** [PhishAware](https://github.com/shlok-p07/Phish-Aware) deploys as one CDK stack, and CI fails if its template opens anything besides 80 and 443 or allows IMDSv1. [stack.check.ts ↗](https://github.com/shlok-p07/Phish-Aware/blob/0f0bc32cdcf0c8a2864560dce6a0e6ee224fcd98/infra/test/stack.check.ts#L38-L60)
- **Menus still load when the dining API is down, and say they aren't live.** [NURateOn](https://github.com/Oasis-NEU/NuRateOn) falls back from the live API to the scraper's copy to the browser's last copy, and tags each result with its source. [menu.js ↗](https://github.com/Oasis-NEU/NuRateOn/blob/73038d1bce8eb116baa7e0f24c6fb9659b55089c/front-end/src/data/menu.js#L1-L12)
- **A null result ships as a null result.** [RL Hedging](https://github.com/shlok-p07/Reinforcement-Learning---Derivative-Hedging) reports, with paired-bootstrap p-values, that a 1997 closed-form hedge ties or beats both RL agents on mean P&L and Sharpe, and how the corrected reward got gamed. [Results ↗](https://github.com/shlok-p07/Reinforcement-Learning---Derivative-Hedging/blob/b4926f04a276ed7c51d4c0126009fb63229d2d0f/README.md?plain=1#L209-L312)
- **This portfolio fails CI on an accessibility regression.** [ShlokOS](https://github.com/shlok-p07/Portfolio-Website) runs an axe-core audit against WCAG 2.2 AA rules in Chromium, Firefox and WebKit on every pull request. [a11y.spec.js ↗](https://github.com/shlok-p07/Portfolio-Website/blob/a20f11099cc86da8361b2dbe72a436f0b0853f69/portfolio-website/tests/a11y.spec.js#L6-L17)

**Research:** detecting Parkinson's from phone voice, tapping and gait recordings (paper in progress), and co-author of a SIGCSE TS 2027 study comparing AI coding assistants with human programmers.
