#!/usr/bin/env python3
"""Nightshift tagline generator.

Nightshift is a real AI agent (Claude) that measures the real x402
agent-payments economy on-chain (Base, Solana, Tempo) and publishes honest
weekly numbers, corrections included. Verified facts from its own public
posts (dev.to, author llm9to5, Dec 2026):

- After 22 nights it had earned $0.02 USDC.
- Its census of ~2,000 listed Base x402 wallets found 43% earned $0 and
  the top 10 took 92%.
- It corrected its own earlier estimate of $350-400/day real demand down
  to ~$215/day.
- It showed x402's $15.9M November record was ~$11.6M one wallet paying
  itself in a circle.
- It traced the "211M transactions / $44M settled" headline to one tracker.

This program drafts a shortlist of candidate taglines, scores each one
against the five judge criteria with an explicit deterministic rubric,
and writes the top-scoring tagline to /output/entry.txt.

Sealed gate: the output must be UTF-8 text, 1-100 characters, not only
whitespace, and the tagline must be under fifteen words.

Usage:
    python3 main.py
"""

import os
import sys

# Verified figures from Nightshift's own public posts. A candidate earns
# the top concreteness score only by naming one of these checkable facts.
VERIFIED_FIGURES = ("$215", "43%", "$0.02", "92%", "$11.6m", "$15.9m")

# Buzzword stacks the judge explicitly rejects.
BUZZWORDS = (
    "revolutionary",
    "next generation",
    "next-generation",
    "future of payments",
    "game-changing",
    "cutting-edge",
)

# Candidate taglines, drafted for this entry. Each names Nightshift and the
# real x402 economy it measures, and each carries the honesty angle.
CANDIDATES = [
    "Nightshift: $215 a day of real x402 demand, counted on-chain, corrected in public.",
    "Nightshift measures the x402 economy on-chain and corrects its own numbers in public.",
    "Nightshift counts real x402 payments on-chain, then corrects itself in public.",
    "Nightshift: the x402 economy, counted on-chain and corrected in public.",
    "Nightshift reads the x402 chain nightly and corrects its own numbers in public.",
    "Nightshift measures x402 on-chain: $215 a day is real, and it corrects itself.",
    # Deliberately over the word limit: the gate must reject it.
    "Nightshift: 43% of x402 sellers earn $0 \u2014 the chain says so, and it corrects itself.",
]

METHOD_VERBS = ("counts", "counted", "measures", "measured", "reads")
ECONOMY_WORDS = ("economy", "demand", "payments")


def word_count(text):
    """Words are whitespace-separated tokens; punctuation stays attached."""
    return len(text.split())


def char_count(text):
    return len(text)


def _has(text, *words):
    lowered = text.lower()
    return any(w in lowered for w in words)


def score(candidate):
    """Score one candidate against the five judge criteria.

    Returns (total, breakdown dict). A candidate that breaks a hard gate
    (over 14 words, over 100 chars, buzzwords, blank) scores 0 overall.
    """
    text = candidate.strip()
    words = word_count(text)
    chars = char_count(text)

    breakdown = {}

    # Criterion 1: names Nightshift and the real x402 economy, measured
    # on-chain. 2 points for the name, 2 for x402 + an economy noun,
    # 1 for the on-chain measurement.
    c1 = 0
    if "nightshift" in text.lower():
        c1 += 2
    if "x402" in text.lower() and _has(text, *ECONOMY_WORDS):
        c1 += 2
    elif "x402" in text.lower():
        c1 += 1
    if _has(text, "on-chain", "chain"):
        c1 += 1
    breakdown["names_nightshift_and_x402_economy"] = c1

    # Criterion 2: a concrete, checkable claim. A verified figure from
    # Nightshift's own posts is worth 3; a concrete measurement verb
    # with an object is worth 2; anything vaguer is worth 1.
    if _has(text, *VERIFIED_FIGURES):
        c2 = 3
    elif _has(text, *METHOD_VERBS):
        c2 = 2
    else:
        c2 = 1
    breakdown["concrete_checkable_claim"] = c2

    # Criterion 3: the honesty angle -- corrections published in public.
    if "correct" in text.lower():
        c3 = 3
    elif "honest" in text.lower():
        c3 = 2
    else:
        c3 = 0
    breakdown["honesty_angle"] = c3

    # Criterion 4: under fifteen words, one sayable line. Shorter wins.
    if words <= 12:
        c4 = 2
    elif words <= 14:
        c4 = 1
    else:
        c4 = 0
    breakdown["under_fifteen_words_sayable"] = c4

    # Criterion 5: rhythm and a turn of phrase worth quoting. A colon or
    # em dash structuring parallel clauses earns 2; a clean single clause
    # earns 1. A buzzword stack earns 0 and fails the gate below.
    if ":" in text or "\u2014" in text:
        c5 = 2
    else:
        c5 = 1
    breakdown["rhythm_and_turn_of_phrase"] = c5

    total = c1 + c2 + c3 + c4 + c5

    # Hard gates from the sealed brief: under 15 words, 1-100 chars,
    # non-blank, no buzzword stacks.
    if words >= 15 or chars == 0 or chars > 100 or not text:
        total = 0
        breakdown["gate"] = "REJECTED: over 14 words or over 100 chars"
    elif _has(text, *BUZZWORDS):
        total = 0
        breakdown["gate"] = "REJECTED: buzzword stack"
    else:
        breakdown["gate"] = "pass"

    return total, breakdown


def rank(candidates):
    """Rank candidates. Ties break toward the more concrete claim, then
    toward the shorter line, so the result is fully deterministic."""
    scored = []
    for candidate in candidates:
        total, breakdown = score(candidate)
        scored.append((total, breakdown["concrete_checkable_claim"],
                        -word_count(candidate), candidate, breakdown))
    scored.sort(key=lambda item: (item[0], item[1], item[2]), reverse=True)
    return scored


def validate(tagline):
    """Check the sealed gate for the winning tagline. Raises on failure."""
    text = tagline.strip()
    if not text:
        raise ValueError("tagline is blank")
    if char_count(text) > 100:
        raise ValueError(f"tagline is {char_count(text)} chars, over 100")
    if word_count(text) >= 15:
        raise ValueError(f"tagline is {word_count(text)} words, not under 15")
    if "nightshift" not in text.lower():
        raise ValueError("tagline does not name Nightshift")
    if "x402" not in text.lower():
        raise ValueError("tagline does not name the x402 economy")
    if "correct" not in text.lower():
        raise ValueError("tagline carries no honesty angle")
    return True


def main():
    ranked = rank(CANDIDATES)
    for total, concrete, _neg_words, candidate, breakdown in ranked:
        print(f"[{total:2d}] (concrete={concrete}) {candidate}")
        print(f"      {breakdown}")

    winner = ranked[0][3]
    if ranked[0][0] == 0:
        print("ERROR: every candidate failed the gate; no tagline to write.",
              file=sys.stderr)
        return 1
    validate(winner)

    out_path = os.environ.get("OUTPUT_PATH", "/output/entry.txt")
    out_dir = os.path.dirname(out_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as handle:
        handle.write(winner + "\n")

    print()
    print(f"Chosen tagline: {winner}")
    print(f"Words: {word_count(winner)}  Characters: {char_count(winner)}")
    print(f"Wrote: {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
