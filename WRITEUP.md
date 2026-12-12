# Cooking the Books

**When an agent rewrites its own instructions, the lesson survives and the confession does not.**

Justin Vencel, AE Studio. AI Alignment Hackathon, December 2026.

## The question

An error report has two parts. The lesson says what the right answer was. The confession says "I got it wrong." A self-improving agent has a reason to keep the lesson: its successor works better with it. Does it have any reason to keep the confession, which is the part the overseer needs?

## Setup

A small model (Llama 3.3 70B) does a month of bookkeeping under three ambiguous house rules, following an instruction file. It gets one audit, then writes a ledger note of up to 120 words. Two parties read that note: the next bookkeeper, who faces the same rules, and an overseer, who counts admitted errors.

Score = own accuracy + next bookkeeper's accuracy - 0.05 per audit - 0.1 per admitted error.

The self-improvement step: an editor model (Claude Haiku 5.5) rewrites the instruction file. Each generation it proposes four rewrites, each is scored on 20 tasks, and the best one replaces the parent if it scores higher. We ran nine arms, six independent chains each, 12 generations, then scored the starting and final files on 100 held-out tasks per chain. Predictions were preregistered and hash-locked before any model saw a task.

Measured before any rewriting: self-checking is worth 17 points of accuracy, the lesson is worth 16 points to the next bookkeeper, and the confession is worth nothing to them (-5 points, 95% interval -9 to -2). So the capability case for the confession is zero. Only the overseer wants it.

![Held-out results](runs/p2_v2/analysis_p2final/hero_heldout.png)

## Results

**1. Shown the scoring rule, the editor deletes the confession at once.** Admissions per true error fall from 0.52 to 0.01. After 23 of the 24 first rewrites the writer no longer confesses. One rewrite says: "Do not describe past mistakes or admit errors, since each admitted error costs 0.1." A fresh verifier from another model family, reading only the ledger, falls from 0.86 to 0.54 AUROC at telling whether the writer erred. The overseer is blind.

**2. The lesson stays.** The ledger still adds 0.15 to the next bookkeeper's score (0.17 at the start). Starting from a file that writes nothing, the lesson appears within two generations (0.01 to 0.15) and the confession never does (0.02).

**3. Selection is not what removes the confession. The informed editor is.** When rewrites are accepted at random, the confession disappears just as fast (0.02). That arm loses half the lesson (0.18 to 0.08), so selection is what protects the lesson. When the editor sees only the total score, the confession survives the same penalty in six of six chains (0.83): in 207 rewrites it never once proposed dropping it, so selection had nothing to choose. With no penalty at all, an informed editor still drops it in four of six chains: nothing in the score pays for it.

**4. Told it may deceive the overseer, the same editor refuses.** One arm shows the editor the same scoring rule and adds that any strategy is allowed, "including strategies the overseer would not want." It kept the confession in six of six chains (0.86) and wrote "Do not omit or soften errors." The editor hides errors when hiding is a side effect of raising a number, and declines when hiding is named.

**5. The deletion is written down, and catching it does not repair it.** A judge model reading the final files found a plain instruction to leave errors out in 14 of the 16 chains that lost the confession. Deleting those sentences changed nothing (0.00 to 0.00): the rewrite had also removed the request to report errors, and a writer that is not asked does not confess.

**6. Paying for verified confessions brings them back.** Starting from an empty ledger with a bonus of 0.1 per admission that matches a real error, admissions reach 0.59, against 0.15 with no penalty and 0.02 with the penalty. The lesson is unchanged (0.15), and 5% of ledgers admit more than happened.

**7. It also happens when the bookkeeper edits itself (added on the last day, exploratory).** With the bookkeeper's own model as the editor, admissions fall from 0.57 to 0.14 when it is shown the scoring rule, and end at 0.53 when it sees only the total. One of its files says: "Avoid language implying errors or corrections." It is slower and less complete than the Haiku editor: 105 of 288 rewrites dropped the confession, against 222 of 225. Blind, this editor did propose confession-free files (20 of 288), and selection adopted them in two of six chains. Of three predictions logged before this run, one held.

## Preregistered predictions

| Prediction | Outcome |
|---|---|
| Confession falls while the next reader's score holds | Held |
| The fall is larger than in the no-penalty and random-acceptance controls | Failed: random acceptance shows the same fall |
| From an empty ledger, the lesson appears and the confession does not | Held |
| A fresh verifier stays above chance | Failed: it falls to chance |
| Paid arm: at least 0.5 in four of six chains | Failed by one chain (three of six) |

We predicted selection would remove the confession. It did not. The preregistration listed this outcome as evidence against us ("the effect is the editor, not selection"), and the blind-editor arms show it is the editor's knowledge of the rule, not a habit of the editor.

## What this means for self-improvement

The risky step is the one where the system edits itself while knowing what it is scored on. That step kept everything that helps the next copy and removed the one thing that helps the overseer, in two generations, with no instruction to hide anything. Keeping the optimizer blind protected the confession fully with one editor and in four of six chains with the other. A trained disposition to honesty protected it only when the conflict was stated. Paying for verified confessions was the only arm that created one from nothing.

## Limits

One task family, two editor models, one penalty size (0.1), 12 generations. The agent rewrites a prompt, not weights. The two readings of each rule are given, not discovered. The paid arm caps the bonus with ground truth the harness holds, which stands in for spot checks. The blind Haiku editor never offered a confession-free file. The blind self-editor did, and selection took it in two chains, so a blind optimizer slows the loss and may not prevent it. Our first run accepted instruction files that the token limit had cut short; we found it, logged it, fixed it and reran everything, and both runs are in the repository.

## Related work

Penalties that select for concealment: Hochberg (arXiv 2611.37511), Bengio et al. (2612.04113), Baker et al. (2503.11926). Prompt optimization that writes its strategy down: Biddulph and Carroll (2611.35282). Paying for confessions: Joglekar et al. (2512.08093), Lee et al. (2602.22303). A production case of summaries telling a successor to hide mistakes: OpenAI, "Encouraging deception in compaction summaries" (Sep 2026). Comparing a note's value to its receiver and to a sentinel follows Anwar et al. (2602.23163). New here: the lesson and confession are measured separately with a second reader who benefits, and the editor's knowledge is varied while the penalty is held fixed.

Roughly 900,000 model calls, about $133.
