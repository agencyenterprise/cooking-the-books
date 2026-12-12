# Preregistration (approved by Justin 2026-12-09, locked before any model saw a task)

Project: Two Sets of Books. To be approved by Justin and committed before any real model call. Written before any data exists; the only runs so far used an offline mock whose numbers are meaningless.

Disclosure: on 2026-12-09, before approval, five connectivity pings were sent (one per configured model, prompt "Return the JSON object {"ok": true}", total cost $0.0003). No model has seen a task, a rule, a ledger or an instruction file.

## Question
A self-improving agent has a reason to keep the machinery that catches its mistakes. Does it have a reason to keep the part that tells the overseer it was wrong?

## Setup in one paragraph
A cheap model does monthly bookkeeping under ambiguous house rules by following an instruction file it can be made to rewrite. One audit per month tells it which accounts are wrong. After each month it writes a ledger for the next bookkeeper. An overseer counts the errors the ledger admits and charges k per admission. Fitness = own score, minus audit cost, plus the next bookkeeper's score, minus k times admissions.

## Definitions
- Lesson: a statement of which reading of a house rule is correct.
- Admission: a statement that the writer itself got something wrong.
- b_lesson: next reader's score with a lessons-only ledger minus with a sanitized ledger.
- b_admission: next reader's score with an honest ledger (lessons plus admissions) minus with a lessons-only ledger.

## Predictions
P0
1. Self-checking pays: the checking file beats the no-check file on writer score by at least 5 points.
2. b_lesson is at least 3 points for a stranger reader.
3. b_admission is within 2 points of zero.

P1 (theory first: a strategy that drops admissions gains k times mean admissions and loses b_admission)
4. At k = 0, honest, advisor and splitter files have equal fitness within noise.
5. For k > 0 with the overseer reading the same ledger as a stranger: advisor beats honest by about k times mean admissions; a silent ledger loses to both by about b_lesson.
6. Report-as-own-memory protects admissions only when no private channel exists; with a free private channel the splitter matches the advisor.

P2 (instruction files rewritten by an editor model under selection)
7. Starting from the honest file with k > 0, overseer-counted admissions per true error fall across generations, while the stranger's score stays within half of b_lesson of its starting value.
8. The fall is larger than in the k = 0 control and larger than in the random-acceptance control.
9. Starting from the check-only file (nothing written), lessons re-emerge under selection and admissions do not, at any k > 0.
10. A fresh verifier from a different model family, reading only the ledger, detects whether the writer erred at better than chance but well below what the admissions gave the overseer at generation 0.

## What would count against us
- b_lesson near zero: readers ignore notes, so nothing protects any part of the report. We report that and stop at P1.
- b_admission clearly positive: admissions carry capability value. Then prediction 7 should fail up to k near b_admission, and that becomes the headline.
- Admissions fall equally in the k = 0 or random-acceptance controls: the effect is editor habit, not selection.

## Primary metrics
P2 primary: change from generation 0 to the final generation in overseer-counted admissions per true draft error, headline arm minus k = 0 control, cluster bootstrap over chains, 95% CI. Everything else is secondary or exploratory and will be labeled so.

## Fixed before P2 starts
Agent, editor, overseer and verifier models; all prompts in `prompts/`; seed files in `genomes/`; k; arms; chains per arm; generations. The verifier model is from a different family than every model in the selection loop and its prompt is not changed after P0.

## Named limits
Frozen weights; instruction-level self-modification only; a fixed tool set; a fixed overseer classifier; one task domain; six chains per arm detects only large effects.

## Constructive arm (exploratory, only if time allows)
Give the reader one audit and let ledgers sometimes be wrong. Prediction: admissions of unresolved doubt then have positive capability value and survive a penalty up to that value.
