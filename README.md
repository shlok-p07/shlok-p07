<a href="https://www.shlokpatel.tech"><img src="assets/shlokos.svg" width="100%" alt="ShlokOS, my portfolio, booting into a desktop. An About window shows my photo and Shlok Patel: CS and FinTech at Northeastern, class of 2029; software engineering co-op at Travelers from January 2027; builds backend, cloud and applied ML; open to Summer 2027 internships. A terminal lists my projects and opens shlokpatel.tech."></a>

<p align="center">
<a href="https://www.shlokpatel.tech"><img src="assets/pill-site.svg" height="36" alt="Open ShlokOS"></a>
<a href="https://www.shlokpatel.tech/Shlok_Patel_Resume.pdf"><img src="assets/pill-resume.svg" height="36" alt="Resume"></a>
<a href="https://www.linkedin.com/in/-shlokpatel"><img src="assets/pill-linkedin.svg" height="36" alt="LinkedIn"></a>
<a href="mailto:patel.s15@northeastern.edu"><img src="assets/pill-email.svg" height="36" alt="Email patel.s15@northeastern.edu"></a>
</p>

<p align="center">
<a href="https://github.com/krish1patel/LevelEdge"><img src="assets/card-leveledge.svg" width="49%" alt="LevelEdge: on record before the close it predicts. Each forecast is hash-chained to the one before, and an outside authority timestamps every batch (RFC 3161), so no forecast can be added or changed once its outcome exists. Co-maintainer: ledger, forecaster v2, AWS."></a>
<a href="https://github.com/shlok-p07/Phish-Aware"><img src="assets/card-phishaware.svg" width="49%" alt="PhishAware: grades the cues each learner misses. Writes role-specific phishing across six channels. It runs on one AWS CDK stack, and CI fails if the template opens any port but 80 and 443, so the server has no SSH. Team lead, AWS infrastructure and ML."></a>
</p>
<p align="center">
<a href="https://github.com/Oasis-NEU/NUHire"><img src="assets/card-nuhire.svg" width="49%" alt="NU Hire: a raw resume can't reach the model. The Gemini client only takes StrippedText, a branded type that only the redactor makes, so sending contact details is a compile error, not a code-review catch. Lead of the AI resume screener; owns CI."></a>
<a href="https://github.com/SGAOperations/website-development/pull/165"><img src="assets/card-sga.svg" width="49%" alt="SGA website: problems flagged before a page goes live. Lead engineer on the CMS replacing Student Government's Squarespace site. My accessibility layer, in review as pull request 165, adds keyboard-only editing and checks alt text, contrast, headings and link text, and asks before a page with errors is published."></a>
</p>
<p align="center">
<a href="https://github.com/Oasis-NEU/NuRateOn"><img src="assets/card-nurateon.svg" width="49%" alt="NURateOn: menus still load when the dining API is down. Reads Northeastern's dining menus live, then falls back to a scraper cache, the copy on the device and a bundled schedule, and labels each page with which one it shows. Lead author and sole maintainer."></a>
<a href="https://github.com/shlok-p07/Reinforcement-Learning---Derivative-Hedging"><img src="assets/card-hedging.svg" width="49%" alt="RL option hedging: can reinforcement learning out-hedge delta hedging? No. PPO and SAC agents hedged a short call on SPY across 10,800 episodes, each comparison tested with a 10,000-resample paired bootstrap, and a 1997 closed-form hedge tied or beat both. The repo leads with that null result."></a>
</p>

<details>
<summary><b>Where each claim is enforced in code</b></summary>

- LevelEdge's ledger rules: [forecast-ledger.md](https://github.com/krish1patel/LevelEdge/blob/fe5488afd57870e61971b521f9bcaf8b81be64ac/docs/forecast-ledger.md?plain=1#L34-L36)
- PhishAware's port check that fails CI: [stack.check.ts](https://github.com/shlok-p07/Phish-Aware/blob/0f0bc32cdcf0c8a2864560dce6a0e6ee224fcd98/infra/test/stack.check.ts#L52-L60)
- NU Hire's Gemini client, which only takes `StrippedText`: [gemini.ts](https://github.com/Oasis-NEU/NUHire/blob/cfdffd4670c8d02c070e1f4a05649b9c0a792d25/api/src/config/gemini.ts#L3-L12)
- SGA's accessibility checker, in review: [pull request #165](https://github.com/SGAOperations/website-development/pull/165)
- NURateOn's fallback order: [menu.js](https://github.com/Oasis-NEU/NuRateOn/blob/73038d1bce8eb116baa7e0f24c6fb9659b55089c/front-end/src/data/menu.js#L1-L12)
- The hedging results and their bootstrap tests: [README.md](https://github.com/shlok-p07/Reinforcement-Learning---Derivative-Hedging/blob/b4926f04a276ed7c51d4c0126009fb63229d2d0f/README.md?plain=1#L209-L312)

</details>

**Research:** Parkinson's detection from phone voice, tapping and gait (paper in progress) · co-author of a study of AI coding tools in CS education (SIGCSE&nbsp;TS&nbsp;2027)
