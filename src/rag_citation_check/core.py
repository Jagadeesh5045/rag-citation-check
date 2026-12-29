"""Deterministic citation checking for RAG answers.

This module is a transparent heuristic checker, not an LLM judge.
It verifies that a claim's quoted evidence, or the claim text itself,
is actually present in or closely supported by the retrieved passage
it cites. Everything runs offline with the standard library only.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, field

_WORD = re.compile(r"[a-z0-9]+")
_CITATION = re.compile(r"\[([A-Za-z0-9_-]+)\]")
_SENTENCE = re.compile(r"(?<=[.!?])\s+")

# Cosine at or above this is treated as supported when there is no
# exact quote match. The value is deliberately visible and tunable:
# it is a heuristic boundary, not a truth score.
DEFAULT_THRESHOLD = 0.35


def normalise(text: str) -> str:
    """Lowercase, collapse whitespace, strip surrounding quotes."""
    text = text.strip().strip("\"'“”‘’")
    return re.sub(r"\s+", " ", text.lower())


def tokens(text: str) -> list[str]:
    return _WORD.findall(text.lower())


def cosine(a: str, b: str) -> float:
    """TF cosine similarity between two texts, standard library only."""
    ca, cb = Counter(tokens(a)), Counter(tokens(b))
    if not ca or not cb:
        return 0.0
    dot = sum(ca[w] * cb[w] for w in ca.keys() & cb.keys())
    norm = math.sqrt(sum(v * v for v in ca.values())) * math.sqrt(
        sum(v * v for v in cb.values())
    )
    return dot / norm if norm else 0.0


@dataclass
class ClaimResult:
    claim: str
    source: str | None
    verdict: str  # "supported", "unsupported" or "no_citation"
    score: float
    reason: str


@dataclass
class Report:
    results: list[ClaimResult] = field(default_factory=list)

    @property
    def supported(self) -> int:
        return sum(r.verdict == "supported" for r in self.results)

    @property
    def unsupported(self) -> int:
        return sum(r.verdict == "unsupported" for r in self.results)

    @property
    def no_citation(self) -> int:
        return sum(r.verdict == "no_citation" for r in self.results)

    @property
    def ok(self) -> bool:
        return self.unsupported == 0 and self.no_citation == 0

    def to_dict(self) -> dict:
        return {
            "summary": {
                "claims": len(self.results),
                "supported": self.supported,
                "unsupported": self.unsupported,
                "no_citation": self.no_citation,
                "ok": self.ok,
            },
            "results": [
                {
                    "claim": r.claim,
                    "source": r.source,
                    "verdict": r.verdict,
                    "score": round(r.score, 4),
                    "reason": r.reason,
                }
                for r in self.results
            ],
        }

    def to_text(self) -> str:
        lines = []
        for r in self.results:
            mark = {"supported": "OK ", "unsupported": "BAD", "no_citation": "???"}[
                r.verdict
            ]
            lines.append(f"[{mark}] {r.verdict} (score {r.score:.3f}) {r.claim}")
            lines.append(f"      {r.reason}")
        lines.append(
            f"Summary: {len(self.results)} claims, {self.supported} supported, "
            f"{self.unsupported} unsupported, {self.no_citation} without citation."
        )
        return "\n".join(lines)


def check_claim(
    claim: str,
    passages: dict[str, str],
    source: str | None = None,
    quote: str | None = None,
    threshold: float = DEFAULT_THRESHOLD,
) -> ClaimResult:
    if not source:
        return ClaimResult(claim, None, "no_citation", 0.0,
                           "claim has no citation")
    if source not in passages:
        return ClaimResult(claim, source, "unsupported", 0.0,
                           f"cited source '{source}' is not in the retrieved passages")
    passage = passages[source]
    evidence = quote if quote else claim
    if normalise(evidence) and normalise(evidence) in normalise(passage):
        return ClaimResult(claim, source, "supported", 1.0,
                           "quoted evidence appears verbatim in the cited passage")
    score = cosine(evidence, passage)
    if score >= threshold:
        return ClaimResult(
            claim, source, "supported", score,
            f"text overlap with cited passage is {score:.3f}, at or above "
            f"the {threshold} threshold (heuristic, review paraphrases)")
    return ClaimResult(
        claim, source, "unsupported", score,
        f"text overlap with cited passage is {score:.3f}, below the "
        f"{threshold} threshold, and no verbatim quote was found")


def claims_from_answer(answer: str) -> list[dict]:
    """Split an answer into sentences and read [source-id] citations."""
    claims = []
    for sentence in _SENTENCE.split(answer.strip()):
        sentence = sentence.strip()
        if not sentence:
            continue
        found = _CITATION.findall(sentence)
        text = _CITATION.sub("", sentence).strip()
        text = re.sub(r"\s+", " ", text).rstrip(" .") + "."
        claims.append({"text": text, "source": found[0] if found else None})
    return claims


def check(payload: dict, threshold: float = DEFAULT_THRESHOLD) -> Report:
    """Check a payload dict.

    Expected shape:
        {
          "passages": [{"id": "p1", "text": "..."}],
          "claims": [{"text": "...", "source": "p1", "quote": "..."}]
        }
    or, instead of "claims", an "answer" string whose sentences carry
    [p1] style citations.
    """
    passages = {p["id"]: p["text"] for p in payload.get("passages", [])}
    claims = payload.get("claims")
    if claims is None:
        claims = claims_from_answer(payload.get("answer", ""))
    report = Report()
    for c in claims:
        report.results.append(
            check_claim(c.get("text", ""), passages,
                        source=c.get("source"), quote=c.get("quote"),
                        threshold=threshold))
    return report
