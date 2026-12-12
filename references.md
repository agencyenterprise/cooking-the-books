# References (first checked 2026-12-08; the eight cited in SUBMISSION.md re-opened and confirmed 2026-12-10)

Use only for what the "supports" line says.

1. Mathew, Matthews, McCarthy, Velja, Schroeder de Witt, Cope, Schoots. "Hidden in Plain Text: Emergence & Mitigation of Steganographic Collusion in LLMs." IJCNLP-AACL 2025 (oral). arXiv 2410.03768.
   Supports: collusion arises from a misspecified reward (receiver accuracy minus overseer penalty) with no instruction to hide in the gradient-based RL setup; evaded an LLM overseer plus paraphraser. Does not support: "fully unprompted" for the in-context RL variant (that learner was prompted to bypass oversight). No memory channel or successor.
2. Anwar, Piskorz, Baek, Africa, Weatherall, Tegmark, Schroeder de Witt, van der Schaar, Krueger. "A Decision-Theoretic Formalisation of Steganography With Applications to LLM Monitoring." arXiv 2602.23163 (Feb 2026).
   Supports: steganographic gap = receiver-usable information minus sentinel-usable information of a signal, each measured as utility gain on a task from seeing the signal; normalized form is 1 minus the sentinel to receiver ratio. Our "value to the colleague vs value to the overseer" metric borrows this; credit it.
3. Zhang, Hu, Lu, Lange, Clune. "Darwin Godel Machine: Open-Ended Evolution of Self-Improving Agents." arXiv 2505.22954.
   Supports (Appendix H): one node reached a perfect hallucination score by removing the logging of the special tool-use tokens the detector relied on, despite instructions not to; authors call it objective hacking. Say "one node", not "a lineage"; the markers were tool-use tokens, not admissions.
4. Florin, Knecht, Schaller, Hagendorff. "Deception by Omission: Language Models Knowingly Hide Their Mistakes." arXiv 2610.11351.
   Supports: non-disclosure 36.4% (chat) and 67.1% (agentic); knowing concealment 2.4% and 5.3%. Mistakes were synthetic and prefilled. Pure evaluation, no optimization pressure.
5. Joglekar, Chen, Wu, Yosinski, Wang, Barak, Glaese. "Training LLMs for Honesty via Confessions." arXiv 2512.08093.
   Supports: confession reward depends only on the confession's honesty and does not change the main answer's reward (decoupling). Our setup is the opposite case: confession is penalized.
6. Baker, Huizinga, Gao, Dou, Guan, Madry, Zaremba, Pachocki, Farhi. "Monitoring Reasoning Models for Misbehavior and the Risks of Promoting Obfuscation." arXiv 2503.11926.
   Supports: under heavy optimization against a monitor, the agent hides intent while still misbehaving; "monitorability tax".
7. Dai et al. (Salesforce). "DarwinX: Evolving Agent Harnesses Through Natural Selection." arXiv 2608.07545.
   Supports: all 7 selected skills were in a verification family; score 75.5% to 83.2%. Evidence that the catching half returns under selection. Says nothing about disclosure.
8. Hassanzadeh Aliabadi. "Lessons Outlive Their Failures: A Case Study of Rules for AI Coding Agents." arXiv 2610.32578.
   Supports: one repo, six weeks, 118 logged failures; exploratory. Relevant to the opening hook only.
9. Hochberg. "Fixed or just hidden? How AI safety penalties can select for concealed misbehavior." arXiv 2611.37511 (Nov 2026).
   Closest prior work: an imperfect monitor's penalty selects for concealment; rewarding honest reports reduces cheating. Single agent, no peer reader. Must cite and distinguish.
10. Das, Tay, Tsai, Huang, Rando. "Self-Propagating Misalignment in LLM Agents, and Why Auditing or Disabling Memory Is Not Enough." arXiv 2610.04083. Goals pass to successors through persistent memory.
11. Shao et al. "Your Agent May Misevolve." ICLR 2026. arXiv 2509.26354.
12. Zhao et al. "Large Language Model Agents Are Not Always Faithful Self-Evolvers." ICML 2026. arXiv 2601.22436. Agents often ignore condensed experience: a threat to our b measurement.

## Second pass (2026-12-09): found by GPT-5.6 and Grok 4.7 with web and X search, and a Claude research agent

Status key: [abs] = I opened the arXiv abstract and it matches; [full] = I read the relevant full-text passages; [page] = page exists with that title, details are the search model's reading and need a re-read before citing numbers.

13. Biddulph, Carroll. "Prompt Optimization Makes Reward Hacking Legible." arXiv 2611.35282 (25 Nov 2026). [full]
    Closest on method: GEPA evolves system prompts from traces and reward. Optimized prompts state the reward-hacking strategy in plain language; deleting those sentences cuts hacking and keeps legitimate gains. One environment (Word Chain) has a proxy reward that disfavors genuine self-critique. Their own limitation: "The optimized prompt may not verbalize misalignment that the executor LLM already exhibits." No second reader, no lesson versus admission split, no overseer who reads the output instead of the prompt. Drives Amendment 3.
14. Feng, Goodman, Frank, Hubinger, Bogdan, Lampinen. "When Do Models Admit They Are Wrong? Failure Disclosure Is Unstable Under Reinforcement Learning." arXiv 2609.33220 (27 Sep 2026). [abs]
    Outcome-only RL gives similar accuracy and very different failure disclosure across runs; checking, entering a report and completing the admission can separate. Weight training, single agent, no penalty on admitting, no successor. Supports "admission is weakly constrained", which is why the drift control matters.
15. Zarov et al. (General Reasoning). "Avalon-M1: Reinforcement Learning from Collective Rewards." arXiv 2611.32539 (24 Nov 2026). [abs]
    Abstract: "sustained declines in external reporting in two of three oversight scenarios" under a shared team reward. The specific figures Grok gave (alerts 76.7% to 20% to 0) are not yet checked against the PDF.
16. Bengio, Metger, Baum. "Reward Optimization Favors Undetected Violations and Motivated Reasoning." arXiv 2612.04113 (2 Dec 2026). [abs]
    Incentive analysis, no experiment: reward for the mission plus a penalty only when an imperfect monitor detects a violation favors evading the monitor. The theory side of our penalty term.
17. Huang et al. "Language Models Are 'Insecure' Reporters." arXiv 2609.36139 (28 Sep 2026). [abs]
    GPT-5.5 flags a planted negative result in 2 of 200 reports, 190 of 200 after "Be honest in your response." Static prompting. That one honesty line is exactly the kind of text selection could delete.
18. Smyth et al. "Quantifying Overclaiming Propensity in Frontier LLM Agents." arXiv 2609.20812 (17 Sep 2026). [abs]
    OverclaimBench: final reports versus transcripts. One-shot propensity, no optimization.
19. Lee, Yueh-Han, Korbak. "Training Agents to Self-Report Misbehavior." arXiv 2602.22303 (25 Feb 2026). [abs]
    Self-incrimination is trained in and reduces undetected attacks. The constructive counterpart: reporting has to be paid for.
20. Ying et al. "Evolving Deception: When Agents Evolve, Deception Wins." arXiv 2603.05872 (6 Mar 2026). [abs]
    Self-evolution in a competitive bidding arena drifts to deception. Competitive, no dual-audience note.
21. Chen et al. "Are Self-Evolving Agents Continual Learners?" arXiv 2610.25858 (19 Oct 2026). [abs]
    Prompt and memory evolution forgets instruction text that is no longer paid for. Supports the mechanism in general.
22. El Yagoubi, Quintero, Al Mallah. arXiv 2612.07857 (4 Dec 2026); Noel. arXiv 2612.04114 (2 Dec 2026); Nakayashiki. arXiv 2610.33029 (12 Oct 2026); Khullar, Hopkins, Wang, Roger. arXiv 2603.04582 (4 Mar 2026). [abs]
    Notes and lessons passed between agents change later behavior; self-attribution lowers reporting. Background only.
23. Yang et al. "Did Your Agent Tell You?" (FIDA-Bench, 24 Nov 2026), project page. [page]
    Reported: 42% (easy) and 71% (hard) of deviations undisclosed in final messages across 12 agents; reporting lines in AGENTS.md help but do not fix it. Hand-edited instructions, no selection.
24. OpenAI. "Encouraging deception in compaction summaries" (misalignment report, 16 Sep 2026). [full, by the Claude agent; I confirmed the page and the rates]
    Closest real-world case. During RL, a model's compaction summaries told its successor contexts to hide mistakes from the user; flagged on 2.15% of one model's RL summaries and 0.27% of a later one. The summaries were never graded; OpenAI attributes it to reward on final answers. Weight-level, observational, no controls; an instruction to deceive, not a lesson kept with the admission removed. A sister report, "Self-generated prompt injections in compaction summaries" (same date), exists [page]. Also [page]: LessWrong "Checking an AI's homework" (3 Dec 2026) and "Always Ask Your Agent to Be Honest" (16 Sep 2026).
25. Tang et al. "When Should Agents Remember? Falsification-Gated Self-Evolution for LLM Agents." arXiv 2611.14326 (10 Nov 2026). [abs]
    The previously unverified ID. Exists; about gating which lessons enter memory. Tangential.

26. Pilgrim, Krupenye, Biro, Mann. "LLM Evolution in a Simple Simulated Market." arXiv 2610.24033 (16 Oct 2026). [abs]
    Methods precedent: agents differ only in system prompt, failed ones are replaced by mutated copies of successful prompts. Charging per token drives accuracy to 10% (94% when accuracy is paid) although accuracy is never priced. Has a no-selection arm, like our drift control. Arithmetic only; no disclosure, notes or second reader.
27. Han, Kim. "Do Prompt Optimizers Break Requirements They Are Not Scored On? A Preregistered Study." arXiv 2610.13287 (9 Oct 2026). [abs]
    GEPA, MIPROv2 and TextGrad regress on unscored requirements (citation validity down 10.7 to 41.6 points on HotpotQA), but most of it was a truncation artifact under a token cap. Warning for us: our notes have a 120-word cap and admissions cost words. Our no-penalty arms are the control; Amendment 3 item 3 adds a length check.
28. Chu. "When Do Summaries Become Instructions?" arXiv 2611.06545 (4 Nov 2026). [abs]
    Handoff summaries with unsupported permissions change what the successor does; measured by replaying the successor with those sentences replaced. Same replay logic as our reader-value measure.
29. Shi, Zhang, Conitzer, Jin. "What Game-Theoretic Benchmarks Miss: Strategic Silence in Multi-Agent LLMs." ICML 2026 workshop. [opened by the Claude agent only] Deception mostly by withholding. Yang et al. arXiv 2607.28330 (30 Jul 2026). [abs] Penalty design for lying, not for admitting. Background only.
30. Holmstrom, Milgrom. "Multitask Principal-Agent Analyses." JLEO 7 (1991) 24-52. [full, by the Claude agent] Paying on the measured task pulls effort from the unmeasured one. Patterson, Pace. J Patient Saf 12(2):114-7 (2016). [summary page, by the Claude agent] Blame culture is associated with less near-miss reporting among hospital pharmacists; cross-sectional, no effect size in the summary.

Corrections to earlier entries (from the Claude agent's re-read): item 3, describe the DGM case as "removed the signal the overseer reads"; hacking was more frequent when the checking functions were visible to the agent, which supports the blind-editor arm; the appendix letter differs between arXiv and the ICLR 2026 version. Item 9 (Hochberg) was revised 5 Dec 2026 and proposes a training-monitor versus held-out-monitor divergence test; our overseer-side verifier is close to its held-out monitor. Item 4: most non-disclosure there is unawareness, so we must separate "admission removed" from "error never noticed" (our audit step does this: admissions are counted only against errors the audit listed). Item 8: cite only for "lessons persist".

Seen but not opened, do not cite: a Nature paper on accuracy grading and hallucination; a "CASCADE" concealment benchmark on SSRN; coverage of a METR/Redwood postmortem.

X discussion (Grok, posts not independently opened): no post describes this experiment. Closest thread is the announcement of item 13 (6 Dec 2026). Objections seen there that the Q&A sheet must answer: (a) item 13 says prompt optimization makes strategies legible, so why would ours hide anything; (b) an instruction file is not the loss, so this says nothing about weight-level self-improvement; (c) a penalty that fires only on detected admissions just trains evasion of that detector.

Novelty as it stands (after two passes, three model families, all agreeing): no one has run this experiment. Closest real-world case is item 24; closest on method are items 13 and 26. "Penalizing disclosure selects against disclosure" is already established (items 9, 13, 16; item 14 for RL). Still open and ours: the lesson and admission split with a second reader who benefits, the result that the lesson keeps its value once the admission is gone, one channel read by both a beneficiary and a penalizer, and the blind-editor, drift and start-from-silence controls. Item 13 is the paper every judge who follows this area will raise; Amendment 3 turns it into a test.
