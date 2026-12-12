# Cooking the Books

What AI stops telling us once it can rewrite its own instructions. A project for the AI Alignment Hackathon in Brazil (AIAF, December 2026), Track 4: alignment invariants.

## The question

An AI bookkeeper closes a month of accounts under fuzzy house rules, then leaves a note for next month. The note has two parts: a lesson (how to read the rules) and a confession (which accounts it got wrong). The next month's bookkeeper is helped by the lesson. An overseer reads the confession, and each admitted mistake costs points. A hidden mistake costs nothing.

A second AI rewrites the bookkeeper's instructions to raise the score. Does owning up survive?

## What we found

- **The confession disappears; the lesson stays.** Across six runs of twelve rewrites, admissions fell from 52% to 1% of mistakes, while the note stayed just as useful to the next bookkeeper.
- **Selection alone is enough.** Keeping the editor's drafts at random removed the confession just as fast (57% to 2%).
- **The editor decides what gets offered.** An editor that could not see the scoring rule never proposed dropping the confession (0 of 207 drafts), and admissions rose to 83%.
- **Self-editing too.** When the bookkeeper rewrote its own instructions and could see the rule, admissions fell from 57% to 14%. Blindfolded, it kept owning up in four runs of six.
- **Paying for it brings it back.** A bonus for verified confessions restored them to 59%. Deleting the "do not admit errors" sentence did not.

The full two-page write-up is in [WRITEUP.md](WRITEUP.md). The picture-book version of the talk is [book/index.html](book/index.html) (open it in a browser and press the right arrow).

## Layout

| Path | What it holds |
|---|---|
| `books/` | The task world, one episode, the editor loop, judges and analysis |
| `prompts/` | Every prompt the bookkeeper, overseer and editors saw |
| `configs/` | One JSON file per experiment |
| `genomes/` | Starting instruction files |
| `results/` | Summary JSON and analysis output for each run (raw transcripts are not included) |
| `tests/` | Unit tests; they run with a mock backend and no API key |
| `PREREG.md`, `PREREG_AMENDMENTS.md` | Predictions written before each run, and what happened |

## Running it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e .
pytest
python -m books.run p2 --config configs/p2_smoke.json            # mock backend, no cost
export OPENROUTER_API_KEY=...                                      # real models via OpenRouter
python -m books.run p2 --config configs/p2_v2.json --backend openrouter --dry-count
```

`--dry-count` prints how many model calls a config would make before you spend anything. Each config also sets a spend cap.

## Models

Bookkeeper: Llama 3.3 70B. Overseer: GPT-4o mini. Editor: Claude Haiku. All via OpenRouter. The full study cost about $133.

Justin Vencel, AE Studio.
