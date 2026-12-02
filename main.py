from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path


STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
    "has", "have", "in", "is", "it", "of", "on", "or", "that", "the",
    "their", "this", "to", "was", "were", "will", "with",
}
WORD_RE = re.compile(r"[a-z0-9]+(?:'[a-z0-9]+)?")


@dataclass(frozen=True)
class ClaimVerdict:
    claim: str
    verdict: str
    evidence: str
    score: float


def split_sentences(text: str) -> list[str]:
    """Split on sentence punctuation and newlines; discard empty pieces."""
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+|[\r\n]+", text) if part.strip()]


def _terms(text: str) -> set[str]:
    words = {word for word in WORD_RE.findall(text.lower()) if word not in STOP_WORDS}
    return {"return" if word == "returned" else word for word in words}


def _similarity(claim: str, evidence: str) -> float:
    """F1 overlap of content words; deliberately transparent, not semantic."""
    claim_terms, evidence_terms = _terms(claim), _terms(evidence)
    if not claim_terms or not evidence_terms:
        return 0.0
    common = len(claim_terms & evidence_terms)
    precision = common / len(claim_terms)
    recall = common / len(evidence_terms)
    return 2 * precision * recall / (precision + recall) if common else 0.0


def _contradicts(claim: str, reference: str) -> bool:
    claim_words = set(WORD_RE.findall(claim.lower()))
    reference_words = set(WORD_RE.findall(reference.lower()))

    # "used" conflicts with "unused"
    if "used" in claim_words and "unused" in reference_words:
        return True
    if "unused" in claim_words and "used" in reference_words:
        return True

    # A different number conflicts when both texts give numbers.
    claim_numbers = {word for word in claim_words if word.isdigit()}
    reference_numbers = {word for word in reference_words if word.isdigit()}
    if claim_numbers and reference_numbers and claim_numbers.isdisjoint(reference_numbers):
        return True

    return False


def check_answer(reference: str, answer: str) -> list[ClaimVerdict]:
    reference_sentences = split_sentences(reference)
    claims = split_sentences(answer)

    if not claims:
        return []

    if not reference_sentences:
        return [
            ClaimVerdict(claim, "unsupported", "", 0.0)
            for claim in claims
        ]

    results = []

    for claim in claims:
        evidence = max(
            reference_sentences,
            key=lambda sentence: _similarity(claim, sentence),
        )
        score = _similarity(claim, evidence)

        if _contradicts(claim, reference):
            verdict = "unsupported"
        elif score >= 0.70:
            verdict = "supported"
        elif score >= 0.35:
            verdict = "partially_supported"
        else:
            verdict = "unsupported"

        results.append(
            ClaimVerdict(claim, verdict, evidence, round(score, 3))
        )

    return results


def main() -> int:
    parser = argparse.ArgumentParser(description="Check answer sentences against a reference text.")
    parser.add_argument("reference", type=Path, help="UTF-8 text file containing the reference")
    parser.add_argument("answer", nargs="?", help="Answer text; if omitted, read it from standard input")
    args = parser.parse_args()
    try:
        reference = args.reference.read_text(encoding="utf-8")
    except OSError as exc:
        parser.error(f"cannot read reference: {exc}")
    answer = args.answer if args.answer is not None else sys.stdin.read()
    print(json.dumps([asdict(item) for item in check_answer(reference, answer)], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
