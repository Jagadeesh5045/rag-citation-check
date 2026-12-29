# rag-citation-check

A small, deterministic checker that flags RAG answer claims whose
citations do not point to supporting retrieved text.

It is a transparent heuristic checker, not an LLM judge. No API key,
no network, standard library only. The same input always gives the
same verdict, and every verdict comes with the reason and the score
behind it.

## Why

RAG answers often carry citations that look convincing and support
nothing. In my Code Sage AI evaluation work, a judge-style scorer
accepted 11 of 20 citation labels while a deterministic verifier
accepted 8 of 20, with 3 judge-overtrust disagreements where the
judge passed a citation the verifier caught. That gap is the reason
this tool exists: check the quote against the passage first, in code
anyone can read, before trusting a score. Details in the preprint:
https://doi.org/10.5281/zenodo.25683486 (repository preprint, not
peer reviewed).

## What it checks

For each claim, one of three verdicts:

- `supported`: the quoted evidence appears verbatim in the cited
  passage, or the text overlap with the passage is at or above a
  visible threshold (default 0.35 TF cosine).
- `unsupported`: a citation exists, but the quote is not in the
  passage and overlap is below threshold, or the cited source was
  never retrieved.
- `no_citation`: the claim cites nothing.

## Install

```bash
pip install .
```

Or run it without installing, from the repository root:

```bash
PYTHONPATH=src python3 -m rag_citation_check examples/demo.json
```

## Usage

Input is JSON: retrieved passages, plus either claims or an answer
whose sentences carry `[id]` citations. The example data in
`examples/demo.json` is synthetic.

```bash
rag-citation-check examples/demo.json
```

Expected output:

```text
[OK ] supported (score 1.000) The clinic opens at 8am on weekdays.
      quoted evidence appears verbatim in the cited passage
[BAD] unsupported (score 0.000) The clinic is open on Sundays.
      text overlap with cited passage is 0.000, below the 0.35 threshold, and no verbatim quote was found
[OK ] supported (score 0.904) Python lists are mutable, tuples immutable.
      text overlap with cited passage is 0.904, at or above the 0.35 threshold (heuristic, review paraphrases)
[???] no_citation (score 0.000) Parking is free for all visitors.
      claim has no citation
Summary: 4 claims, 2 supported, 1 unsupported, 1 without citation.
```

The exit code is 0 when every claim is supported and 1 otherwise,
so it can gate a pipeline. Add `--json` for machine-readable output
and `--threshold` to tune the overlap boundary.

Python API:

```python
from rag_citation_check import check

report = check({
    "passages": [{"id": "p1", "text": "The clinic opens at 8am on weekdays."}],
    "answer": "The clinic opens at 8am on weekdays [p1].",
})
print(report.ok, report.supported)
```

## Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```

9 tests covering verbatim quotes, fabricated quotes, paraphrase
overlap, missing citations, unknown sources, answer parsing and
empty input.

## Honest limits

- Text overlap is not entailment. A claim can share words with a
  passage and still misstate it, and a correct paraphrase with
  different vocabulary can fall below threshold. Treat `supported`
  by overlap as "worth a human look", and verbatim quote matches
  as the strong signal.
- It checks claims against the passages you give it. If retrieval
  returned the wrong passages, the checker will faithfully report
  that the citations do not support the answer, which is the point,
  but it cannot fix retrieval.
- Sentence splitting for `[id]` answers is simple. For production
  use, pass structured claims with explicit quotes.

## Roadmap

- Optional embedding-free synonym handling for paraphrase recall.
- A deepeval community metric wrapping the same core check.
- Report formats for CI annotations.

## Licence

MIT. Built by Jagadeeswara Rao Padala, growing out of the Code Sage
AI dissertation work at Aston University.
