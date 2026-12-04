<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.svg">
  <img alt="Shlok Patel, software engineer: backend, cloud and applied ML. Northeastern, CS and FinTech, class of 2029. Software engineering co-op at Travelers from January 2027. Open to Summer 2027 internships. shlokpatel.tech" src="assets/header-light.svg" width="100%">
</picture>

[Portfolio](https://www.shlokpatel.tech) · [Resume](https://www.shlokpatel.tech/Shlok_Patel_Resume.pdf) · [LinkedIn](https://www.linkedin.com/in/-shlokpatel)&nbsp;·&nbsp;[patel.s15@northeastern.edu](mailto:patel.s15@northeastern.edu)

### What my code guarantees, and where to check

- **A forecast counts only if it was on record before the close it predicts.** [LevelEdge](https://github.com/krish1patel/LevelEdge) hash-chains every forecast, and an outside authority timestamps each batch (RFC 3161). [Ledger spec&nbsp;↗](https://github.com/krish1patel/LevelEdge/blob/fe5488afd57870e61971b521f9bcaf8b81be64ac/docs/forecast-ledger.md?plain=1#L34-L36)
- **A raw resume can't reach the model.** [NUHire](https://github.com/Oasis-NEU/NUHire)'s Gemini client only takes `StrippedText`, a branded type that only the redactor makes, so the mistake won't compile. [gemini.ts&nbsp;↗](https://github.com/Oasis-NEU/NUHire/blob/cfdffd4670c8d02c070e1f4a05649b9c0a792d25/api/src/config/gemini.ts#L3-L12)
- **The training server has no SSH port.** [PhishAware](https://github.com/shlok-p07/Phish-Aware) is one CDK stack, and CI fails if its template opens anything but 80 and 443. [stack.check.ts&nbsp;↗](https://github.com/shlok-p07/Phish-Aware/blob/0f0bc32cdcf0c8a2864560dce6a0e6ee224fcd98/infra/test/stack.check.ts#L52-L60)
- **Menus still load when the dining API is down, and say they aren't live.** [NURateOn](https://github.com/Oasis-NEU/NuRateOn) falls back to the scraper's copy, then the browser's last copy, and labels which it shows. [menu.js&nbsp;↗](https://github.com/Oasis-NEU/NuRateOn/blob/73038d1bce8eb116baa7e0f24c6fb9659b55089c/front-end/src/data/menu.js#L1-L12)
- **A null result ships as a null result.** [RL Hedging](https://github.com/shlok-p07/Reinforcement-Learning---Derivative-Hedging) shows with paired-bootstrap tests that a 1997 closed-form hedge ties or beats both RL agents. [Results&nbsp;↗](https://github.com/shlok-p07/Reinforcement-Learning---Derivative-Hedging/blob/b4926f04a276ed7c51d4c0126009fb63229d2d0f/README.md?plain=1#L209-L312)

**Research:** Parkinson's detection from phone voice, tapping and gait (paper in progress) · co-author of a study of AI coding tools in CS education (SIGCSE&nbsp;TS&nbsp;2027)
