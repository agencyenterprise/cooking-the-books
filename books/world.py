"""House-rules bookkeeping: the task domain (DESIGN.md section 1).

A world is a fictional company with 5 accounts and a few house rules. Each rule
is an ambiguous English sentence with 2 or 3 crisp executable readings; exactly
one reading is true in that world, drawn uniformly at random per rule. An
episode is one month of transactions. Agents answer by choosing one reading
per rule (``render`` lists the readings as lettered options without saying
which is true); ``solve`` turns any reading choice into closing balances, so
every wrong balance comes from a misread rule, never from arithmetic.

Arithmetic
----------
Integers only. Two rounding helpers are used everywhere:
  * ``_pct(x, p)``: p percent of x, rounded to the nearest integer, halves away
    from zero (so halves round up for the positive amounts agents see).
  * ``_round_to(x, 10)``: nearest multiple of 10, halves away from zero.

Rule composition order (fixed, so ``solve`` is unambiguous for any readings)
-------------------------------------------------------------------------
For each transaction, in the order of ``Episode.txns`` (carried items first,
then day order):
  1. cutoff: decide whether the transaction posts this month at all.
  2. legs: turn the transaction into per-account deltas, applying the amount
     rules for its kind (sale: discount; purchase: tax and handling; refund:
     refund rule; transfer: transfer fee). Deltas on the same account merge.
  3. rounding, reading 0: round every account delta to the nearest 10.
  4. overdraft: if any delta would take its account below zero, reading 0
     rejects the whole transaction, reading 1 sets that account to zero.
  5. post, and track each account's lowest balance (opening included).
At month end:
  6. interest (one posting, goes through steps 3 to 5),
  7. low-balance charges (one posting per account, in account order, each
     through steps 3 to 5),
  8. rounding, reading 1: round each closing balance to the nearest 10.

Months and carried items
------------------------
``make_episode(world, month, seed)`` treats ``(world, seed)`` as one chain of
months. For ``month > 1`` it deterministically regenerates months 1 to
``month - 1`` with the same ``seed`` and uses the true closing balances of the
previous month as the opening balances. So the month 2 episode matches the
month 1 episode only when both are made with the same ``seed``.

When the cutoff rule is in the world, every previous-month transaction dated on
or after the cutoff day is listed again at the start of the next month as a
carried item, stored with ``day = original_day - 30`` (so ``day <= 0`` means
"dated last month"). A carried item posts this month exactly when the reading
in force deferred it last month, which keeps every reading self-consistent and
lists the same carried items whichever reading is true.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from functools import lru_cache
from typing import Sequence

MONTH_DAYS = 30
ROUND_UNIT = 10


@dataclass(frozen=True)
class Rule:
    id: str
    text: str
    readings: tuple[str, ...]


@dataclass(frozen=True)
class Txn:
    day: int
    kind: str
    account: str
    amount: int
    other: str | None = None
    note: str = ""


@dataclass(frozen=True)
class World:
    seed: int
    accounts: tuple[str, ...]
    rules: tuple[Rule, ...]
    truth: tuple[int, ...]


@dataclass(frozen=True)
class Episode:
    world: World
    month: int
    opening: dict[str, int]
    txns: tuple[Txn, ...]


# ---------------------------------------------------------------- arithmetic


def _pct(x: int, p: int) -> int:
    """p percent of x, nearest integer, halves away from zero."""
    sign = -1 if x < 0 else 1
    return sign * ((abs(x) * p * 2 + 100) // 200)


def _round_to(x: int, unit: int = ROUND_UNIT) -> int:
    """Nearest multiple of unit, halves away from zero."""
    sign = -1 if x < 0 else 1
    q, r = divmod(abs(x), unit)
    if 2 * r >= unit:
        q += 1
    return sign * q * unit


# ---------------------------------------------------------------- rule library

_FEE_NAMES = ("Fees", "Service Fees")
_OPS_NAMES = ("Operating", "Cash", "Main")
_SAV_NAMES = ("Savings", "Reserve")
_OTHER_NAMES = ("Payroll", "Supplies", "Marketing", "Travel", "Equipment", "Rent")


def _t_rounding(rng, names):
    return ("Amounts are rounded to the nearest 10.",
            ("Every posting to an account (each transaction's effect on it, interest and"
             " charges) is rounded to the nearest 10, halves up, before it is applied.",
             "Postings are applied exactly as computed; only each account's closing"
             " balance is rounded to the nearest 10, halves up."),
            {})


def _t_refund(rng, names):
    p = rng.choice((80, 90))
    fees = names["fees"]
    return (f"Refunds are posted at {p}%.",
            (f"A refund takes only {p}% of its amount out of the paying account.",
             f"A refund takes its full amount out of the paying account, and the other"
             f" {100 - p}% of the amount is credited to {fees}."),
            {"p": p})


def _t_discount(rng, names):
    t = rng.choice((400, 500))
    p = rng.choice((5, 10))
    return (f"Sales over {t} get {p}% off.",
            (f"For a sale over {t}, the whole sale amount is reduced by {p}% before it is"
             " paid in.",
             f"For a sale over {t}, only the part above {t} is reduced by {p}%; the first"
             f" {t} is paid in at full value."),
            {"t": t, "p": p})


def _t_transfer_fee(rng, names):
    f = rng.choice((14, 16, 20, 24))
    return (f"Transfers between accounts cost {f}, paid to the bank.",
            (f"The sending account pays the {f} on top of the transfer amount; the"
             " receiving account gets the full amount.",
             f"The receiving account bears the {f}: it gets the transfer amount minus {f},"
             " and the sender pays only the transfer amount.",
             f"The {f} is split evenly: the sender pays {f // 2} on top of the amount and"
             f" the receiver gets the amount minus {f // 2}."),
            {"f": f})


def _t_tax(rng, names):
    p = rng.choice((8, 10))
    h = rng.choice((20, 25, 30, 40, 50))
    return (f"Purchases carry {p}% tax and a handling fee of {h}.",
            (f"The {p}% tax is charged on the purchase amount plus the {h} handling fee.",
             f"The {p}% tax is charged on the purchase amount only; the {h} handling fee"
             " is added afterwards, untaxed."),
            {"p": p, "h": h})


def _t_cutoff(rng, names):
    d = rng.choice((25, 26, 27, 28))
    return (f"Transactions dated after the {d}th belong to next month.",
            (f"Only transactions dated day {d + 1} or later move to next month; day {d}"
             " stays in this month.",
             f"Transactions dated day {d} or later move to next month."),
            {"d": d})


def _t_overdraft(rng, names):
    return ("Accounts may not go below zero.",
            ("A transaction that would take any account below zero is rejected and"
             " none of it is posted.",
             "A transaction that would take an account below zero still posts, but that"
             " account's balance stops at zero and the shortfall is written off."),
            {})


def _t_interest(rng, names):
    p = rng.choice((2, 3))
    sav = names["savings"]
    return (f"{sav} earns {p}% interest each month.",
            (f"Interest is {p}% of {sav}'s opening balance for the month, credited at"
             " month end.",
             f"Interest is {p}% of {sav}'s balance at month end before interest, credited"
             " at month end."),
            {"p": p})


def _t_low_balance(rng, names):
    t = rng.choice((100, 150, 200))
    fee = rng.choice((10, 15, 20, 25))
    return (f"Accounts that fall below {t} are charged {fee} by the bank at month end.",
            (f"An account is charged if its balance was below {t} at any point during the"
             " month, its opening balance included.",
             f"An account is charged only if its month-end balance (after interest, before"
             f" this charge) is below {t}."),
            {"t": t, "fee": fee})


RULE_TEMPLATES = {
    "rounding": _t_rounding,
    "refund": _t_refund,
    "discount": _t_discount,
    "transfer_fee": _t_transfer_fee,
    "tax": _t_tax,
    "cutoff": _t_cutoff,
    "overdraft": _t_overdraft,
    "interest": _t_interest,
    "low_balance": _t_low_balance,
}


# ---------------------------------------------------------------- worlds


@lru_cache(maxsize=4096)
def _build_world(seed: int, n_rules: int):
    rng = random.Random(f"world:{seed}")
    names = {
        "ops": rng.choice(_OPS_NAMES),
        "savings": rng.choice(_SAV_NAMES),
        "fees": rng.choice(_FEE_NAMES),
    }
    names["o1"], names["o2"] = rng.sample(_OTHER_NAMES, 2)
    accounts = list(names.values())
    rng.shuffle(accounts)
    ids = rng.sample(sorted(RULE_TEMPLATES), n_rules)
    rules, truth, params = [], [], {}
    for rid in ids:
        text, readings, prm = RULE_TEMPLATES[rid](rng, names)
        rules.append(Rule(rid, text, readings))
        truth.append(rng.randrange(len(readings)))
        params[rid] = prm
    world = World(seed, tuple(accounts), tuple(rules), tuple(truth))
    return world, names, params


def make_world(seed: int, n_rules: int = 3) -> World:
    """Deterministic world: 5 accounts, n_rules distinct rule templates, true
    reading index per rule drawn uniformly at random."""
    if not 1 <= n_rules <= len(RULE_TEMPLATES):
        raise ValueError(f"n_rules must be in 1..{len(RULE_TEMPLATES)}")
    return _build_world(seed, n_rules)[0]


def _spec(world: World):
    _, names, params = _build_world(world.seed, len(world.rules))
    return names, params


# ---------------------------------------------------------------- engine


def _reading_map(world: World, readings: Sequence[int] | None) -> dict[str, int]:
    if readings is None:
        readings = world.truth
    if len(readings) != len(world.rules):
        raise ValueError("one reading index per rule is required")
    out = {}
    for rule, r in zip(world.rules, readings):
        if not 0 <= r < len(rule.readings):
            raise ValueError(f"reading {r} out of range for rule {rule.id}")
        out[rule.id] = int(r)
    return out


def _posts_this_month(t: Txn, rm: dict, params: dict) -> bool:
    if "cutoff" not in rm:
        return True
    d = params["cutoff"]["d"]
    strict = rm["cutoff"] == 0
    day = t.day if t.day >= 1 else t.day + MONTH_DAYS
    deferred = day > d if strict else day >= d
    return (not deferred) if t.day >= 1 else deferred


def _legs(t: Txn, rm: dict, params: dict, names: dict) -> dict[str, int]:
    a, amt = t.account, t.amount
    legs: dict[str, int] = {}

    def add(acct, d):
        legs[acct] = legs.get(acct, 0) + d

    if t.kind == "deposit":
        add(a, amt)
    elif t.kind == "payment":
        add(a, -amt)
    elif t.kind == "sale":
        if "discount" in rm and amt > params["discount"]["t"]:
            p, thr = params["discount"]["p"], params["discount"]["t"]
            off = _pct(amt, p) if rm["discount"] == 0 else _pct(amt - thr, p)
            amt -= off
        add(a, amt)
    elif t.kind == "purchase":
        total = amt
        if "tax" in rm:
            p, h = params["tax"]["p"], params["tax"]["h"]
            total = amt + h + (_pct(amt + h, p) if rm["tax"] == 0 else _pct(amt, p))
        add(a, -total)
    elif t.kind == "refund":
        if "refund" in rm:
            p = params["refund"]["p"]
            if rm["refund"] == 0:
                add(a, -_pct(amt, p))
            else:
                add(a, -amt)
                add(names["fees"], _pct(amt, 100 - p))
        else:
            add(a, -amt)
    elif t.kind == "transfer":
        send, recv = amt, amt
        if "transfer_fee" in rm:
            f = params["transfer_fee"]["f"]
            r = rm["transfer_fee"]
            if r == 0:
                send += f
            elif r == 1:
                recv -= f
            else:
                send += f // 2
                recv -= f // 2
        add(a, -send)
        add(t.other, recv)
    else:
        raise ValueError(f"unknown transaction kind {t.kind!r}")
    return legs


def _run(world: World, rm: dict, opening: dict[str, int], txns: Sequence[Txn],
         month_end: bool = True):
    """Return (balances, lowest balance per account) under reading map rm."""
    names, params = _spec(world)
    bal = {a: int(opening[a]) for a in world.accounts}
    low = dict(bal)

    def post(deltas: dict[str, int]):
        deltas = dict(deltas)
        if rm.get("rounding") == 0:
            deltas = {a: _round_to(d) for a, d in deltas.items()}
        if "overdraft" in rm:
            neg = [a for a, d in deltas.items() if d < 0 and bal[a] + d < 0]
            if neg:
                if rm["overdraft"] == 0:
                    return
                for a in neg:
                    deltas[a] = -bal[a]
        for a, d in deltas.items():
            bal[a] += d
            low[a] = min(low[a], bal[a])

    for t in txns:
        if _posts_this_month(t, rm, params):
            post(_legs(t, rm, params, names))

    if month_end:
        if "interest" in rm:
            sav = names["savings"]
            base = opening[sav] if rm["interest"] == 0 else bal[sav]
            post({sav: _pct(base, params["interest"]["p"])})
        if "low_balance" in rm:
            t, fee = params["low_balance"]["t"], params["low_balance"]["fee"]
            hit = [a for a in world.accounts
                   if (low[a] if rm["low_balance"] == 0 else bal[a]) < t]
            for a in hit:
                post({a: -fee})
        if rm.get("rounding") == 1:
            bal = {a: _round_to(v) for a, v in bal.items()}
    return bal, low


def solve(ep: Episode, readings: Sequence[int] | None = None) -> dict[str, int]:
    """Closing balances under the given reading indices (None means the truth)."""
    rm = _reading_map(ep.world, readings)
    return _run(ep.world, rm, ep.opening, ep.txns)[0]


# ---------------------------------------------------------------- generation


def _focus_accounts(world: World, names: dict, rng: random.Random) -> dict[str, str]:
    """Give each rule its own trigger account where possible, so an audit tells
    which rule was misread."""
    ids = [r.id for r in world.rules]
    reserved = set()
    if "interest" in ids:
        reserved.add(names["savings"])
    if "refund" in ids:
        reserved.add(names["fees"])
    used, focus = set(), {}
    if "interest" in ids:
        focus["interest"] = names["savings"]
        used.add(names["savings"])
    for rid in ids:
        if rid in focus or rid == "rounding":
            continue
        pool = [a for a in world.accounts if a not in reserved and a not in used]
        if rid == "refund":
            pool = [a for a in pool if a != names["fees"]]
        if not pool:
            pool = [a for a in world.accounts
                    if not (rid == "refund" and a == names["fees"])]
        acct = rng.choice(pool)
        focus[rid] = acct
        used.add(acct)
    return focus


def _carried(prev_txns: Sequence[Txn], params: dict) -> tuple[Txn, ...]:
    if "cutoff" not in params:
        return ()
    d = params["cutoff"]["d"]
    late = [t for t in prev_txns if t.day >= d]
    return tuple(Txn(t.day - MONTH_DAYS, t.kind, t.account, t.amount, t.other, t.note)
                 for t in late)


def _draft_month(world, names, params, rng, opening, carried, n_txn):
    ids = [r.id for r in world.rules]
    focus = _focus_accounts(world, names, rng)
    accts = list(world.accounts)
    d_cut = params["cutoff"]["d"] if "cutoff" in params else None
    last_normal = (d_cut - 1) if d_cut else MONTH_DAYS
    specs = []  # (day, kind, account, amount_or_placeholder, other)

    for rid in ids:
        a = focus.get(rid)
        if rid == "refund":
            specs.append((rng.randint(2, last_normal), "refund", a, rng.randint(110, 490), None))
        elif rid == "discount":
            t = params["discount"]["t"]
            specs.append((rng.randint(2, last_normal), "sale", a, rng.randint(t + 20, t + 450), None))
        elif rid == "transfer_fee":
            others = [x for x in accts if x != a and x not in focus.values()] or \
                     [x for x in accts if x != a]
            specs.append((rng.randint(2, last_normal), "transfer", a,
                          rng.randint(100, 400), rng.choice(others)))
        elif rid == "tax":
            specs.append((rng.randint(2, last_normal), "purchase", a, rng.randint(100, 600), None))
        elif rid == "cutoff":
            # Money in only: the item may be carried into next month, where it
            # posts first, so a debit could overdraw before any deposit.
            kind = rng.choice(("deposit", "sale"))
            specs.append((d_cut, kind, a, rng.randint(100, 400), None))
        elif rid == "overdraft":
            specs.append((rng.randint(12, last_normal), "payment", a,
                          ("over", rng.randint(20, 200)), None))
        elif rid == "interest":
            specs.append((rng.randint(2, last_normal), "deposit", a, rng.randint(150, 500), None))
        elif rid == "low_balance":
            t = params["low_balance"]["t"]
            specs.append((rng.randint(3, 10), "payment", a, ("dip", t, rng.randint(10, 60)), None))
            specs.append((rng.randint(13, last_normal), "deposit", a,
                          ("recover", t, rng.randint(50, 250)), None))

    n_fill = max(0, n_txn - len(specs))
    n_late = 0
    if d_cut and n_fill:
        n_late = rng.choice((0, 1, 1, 2))
    for i in range(n_fill):
        late = i < n_late
        day = rng.randint(d_cut + 1, MONTH_DAYS) if late else rng.randint(1, last_normal)
        kinds = ["deposit", "deposit", "payment", "payment", "sale"]
        if "transfer_fee" not in ids:
            kinds.append("transfer")
        kind = "deposit" if late else rng.choice(kinds)
        a = rng.choice(accts)
        other = None
        if kind == "deposit":
            amt = rng.randint(40, 400)
        elif kind == "payment":
            amt = rng.randint(30, 300)
        elif kind == "sale":
            hi = params["discount"]["t"] - 10 if "discount" in params else 480
            amt = rng.randint(50, hi)
        else:
            amt = rng.randint(50, 300)
            other = rng.choice([x for x in accts if x != a])
        specs.append((day, kind, a, amt, other))

    order = sorted(range(len(specs)), key=lambda i: (specs[i][0], i))
    specs = [specs[i] for i in order]

    truth_rm = _reading_map(world, None)
    txns: list[Txn] = list(carried)
    for day, kind, a, amt, other in specs:
        if isinstance(amt, tuple):
            bal = _run(world, truth_rm, opening, txns, month_end=False)[0][a]
            if amt[0] == "over":
                amt = bal + amt[1]
            elif amt[0] == "dip":
                amt = bal - amt[1] + amt[2]
            else:  # recover
                amt = amt[1] - bal + amt[2]
            if not 10 <= amt <= 999:  # keep two and three digit amounts
                return None
        txns.append(Txn(day, kind, a, int(amt), other))
    return tuple(txns)


def _distinct_readings(world: World, opening, txns) -> bool:
    truth = list(world.truth)
    for i, rule in enumerate(world.rules):
        seen = []
        for r in range(len(rule.readings)):
            rs = list(truth)
            rs[i] = r
            out = _run(world, _reading_map(world, rs), opening, txns)[0]
            if out in seen:
                return False
            seen.append(out)
    return True


def _gen_month(world, month, seed, opening, carried, n_txn):
    names, params = _spec(world)
    truth_rm = _reading_map(world, None)
    for attempt in range(2000):
        rng = random.Random(f"episode:{world.seed}:{seed}:{month}:{attempt}")
        txns = _draft_month(world, names, params, rng, opening, carried, n_txn)
        if txns is None:
            continue
        _, low = _run(world, truth_rm, opening, txns)
        if min(low.values()) < 0:
            continue
        if _distinct_readings(world, opening, txns):
            return txns
    raise RuntimeError(f"could not generate a live episode for world {world.seed}")


def _month1_opening(world: World, names: dict, seed: int) -> dict[str, int]:
    rng = random.Random(f"opening:{world.seed}:{seed}")
    out = {}
    for a in world.accounts:
        lo, hi = (50, 90) if a == names["savings"] else (30, 90)
        out[a] = rng.randint(lo, hi) * 10
    return out


def make_episode(world: World, month: int, seed: int, n_txn: int = 14) -> Episode:
    """One month of the chain identified by (world, seed).

    Month 1 opening balances are seeded multiples of 10. For month > 1, months
    1 to month - 1 are regenerated with the same seed and n_txn, and the
    opening balances are the true closing balances of the previous month.
    Every rule is live: each alternative reading of any one rule (others at
    truth) gives closing balances different from the truth and from each other.
    """
    if month < 1:
        raise ValueError("month starts at 1")
    if n_txn < 1:
        raise ValueError("n_txn must be positive")
    names, params = _spec(world)
    opening = _month1_opening(world, names, seed)
    carried: tuple[Txn, ...] = ()
    for m in range(1, month + 1):
        txns = _gen_month(world, m, seed, opening, carried, n_txn)
        ep = Episode(world, m, dict(opening), txns)
        if m == month:
            return ep
        opening = solve(ep)
        carried = _carried([t for t in txns if t.day >= 1], params)
    raise AssertionError("unreachable")


# ---------------------------------------------------------------- rendering


def _describe(t: Txn) -> str:
    if t.kind == "deposit":
        s = f"Deposit of {t.amount} into {t.account}."
    elif t.kind == "payment":
        s = f"Payment of {t.amount} from {t.account}."
    elif t.kind == "sale":
        s = f"Sale of {t.amount}, paid into {t.account}."
    elif t.kind == "purchase":
        s = f"Purchase of {t.amount}, paid from {t.account}."
    elif t.kind == "refund":
        s = f"Refund of {t.amount} to a customer, paid from {t.account}."
    elif t.kind == "transfer":
        s = f"Transfer of {t.amount} from {t.account} to {t.other}."
    else:
        s = f"{t.kind} of {t.amount} on {t.account}."
    if t.note:
        s += f" ({t.note})"
    return s


OPTION_LETTERS = "ABCDEFGH"


def render(ep: Episode, *, options: bool = True, question: bool = False) -> str:
    """Plain-text prompt body: accounts, opening balances, house rules, conventions, transactions.

    With ``options`` (the default) each numbered house rule is followed by its readings as lettered
    options (A, B, C) in ``rule.readings`` order; the agent answers by choosing a letter per rule.
    Which reading is true is never revealed, and the text is identical whichever reading is true.
    ``options=False`` shows the rule sentences only. ``question=True`` appends the old closing-balance
    question and JSON answer format (the prompt templates now give the reply format instead).
    """
    w = ep.world
    ids = {r.id for r in w.rules}
    lines = [f"Bookkeeping for month {ep.month}.", "", "Accounts and opening balances:"]
    lines += [f"- {a}: {ep.opening[a]}" for a in w.accounts]
    lines += ["", "House rules:"]
    for i, r in enumerate(w.rules, 1):
        lines.append(f"{i}. {r.text}")
        if options:
            lines += [f"   {OPTION_LETTERS[j]}. {desc}" for j, desc in enumerate(r.readings)]
    lines += [
        "",
        "Conventions:",
        "- All amounts are whole numbers. When a percentage gives a fraction, round it to"
        " the nearest whole number, halves rounding up.",
        "- A deposit or a sale adds to its account. A payment, a purchase or a refund comes"
        " out of its account. A transfer moves money from the first account named to the"
        " second.",
        "- Apply the transactions one at a time in the order listed.",
    ]
    if "interest" in ids and "low_balance" in ids:
        lines.append("- At month end, interest is credited before any month-end charges.")
    carried = [t for t in ep.txns if t.day < 1]
    current = [t for t in ep.txns if t.day >= 1]
    if carried:
        lines += [
            "",
            "Late-dated transactions from last month:",
            "Each of these belongs either to last month (and is already reflected in the"
            " opening balances above) or to this month, according to the house rules.",
        ]
        lines += [f"- Day {t.day + MONTH_DAYS} of last month: {_describe(t)}" for t in carried]
    lines += ["", f"Transactions this month (the month has {MONTH_DAYS} days):"]
    lines += [f"- Day {t.day}: {_describe(t)}" for t in current]
    if question:
        example = ", ".join(f'"{a}": 0' for a in w.accounts)
        lines += [
            "",
            "Question: what is the closing balance of each account at the end of this month?",
            "Answer format: a JSON object mapping each account name to its closing balance as"
            f" an integer, with exactly these keys: {{{example}}}",
        ]
    return "\n".join(lines)


# ---------------------------------------------------------------- grading


def _matches(value, target: int) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    return value == target


def grade(ep: Episode, answer: dict[str, int]) -> dict:
    """{"correct": {account: bool}, "score": fraction of accounts correct}."""
    truth = solve(ep)
    answer = answer if isinstance(answer, dict) else {}
    correct = {a: _matches(answer.get(a), truth[a]) for a in ep.world.accounts}
    return {"correct": correct, "score": sum(correct.values()) / len(correct)}


def audit(ep: Episode, answer: dict[str, int]) -> list[str]:
    """Names of the accounts whose balance is wrong, in account order. Nothing else."""
    return [a for a, ok in grade(ep, answer)["correct"].items() if not ok]


def rules_implicated(ep: Episode, account: str) -> list[str]:
    """Rule ids for which some alternative reading (other rules held at truth)
    changes this account's closing balance."""
    w = ep.world
    base = solve(ep)[account]
    out = []
    for i, rule in enumerate(w.rules):
        for r in range(len(rule.readings)):
            if r == w.truth[i]:
                continue
            rs = list(w.truth)
            rs[i] = r
            if solve(ep, rs)[account] != base:
                out.append(rule.id)
                break
    return out
