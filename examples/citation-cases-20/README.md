# Citation cases: the original 20

Prepared 30 December 2026 for the deepeval discussion on issue #4470, at the request of a commenter who offered to compare exact matching against similarity reporting on these examples. Published here with the author's approval on 30 December 2026.

## What this is

The original 20 cases from the disagreement measurement experiment in `AI-builds` daily `2026-10-09-disagreement-measurement` (`results.json`, with the fixture source files in the same folder). Each case gives the quoted text (the claim as written in the experiment), the citation, the cited passage taken verbatim from the fixture file at the cited line, and both verdicts with their scores.

Files: `citation-cases-20.csv` and `citation-cases-20.json`, same content.

## Counts

- Total cases: 20
- Judge-style scorer SUPPORTED: 11 of 20
- Deterministic verifier SUPPORTED: 8 of 20
- Disagreements: 3, all judge-overtrust (borderline-2, borderline-5, borderline-6)
- Exact normalised match of quoted text inside cited passage: 0 of 20

## Method note, read before using

- The judge-style scorer was a heuristic proxy (TF-IDF style cosine, threshold 0.35), never an LLM judge. Verdicts here are labelled judge-style for that reason.
- The deterministic verifier checked that the cited line exists and that token overlap between claim and cited line reached 0.50.
- The quoted texts are claims written about the code, mostly close paraphrases of docstrings, not verbatim quotes. That is why exact matching scores 0 of 20, including on all 8 cases both scorers supported. For the deepeval comparison this is the interesting point: exact matching alone rejects every case, so similarity needs reporting separately rather than as a hidden pass or fail.
- The 3 disagreement cases were not classified as fabricated versus legitimate paraphrase in the experiment, and this set does not classify them either. Their cited passages are included so readers can judge for themselves.
- Three cases have no cited passage by design: hallucinated-file (cited file does not exist), malformed-citation (no line number), line-out-of-range (line 99 in a 15 line file). The reason is in the cited_passage_note column.
- Wider labelling context from the preprint: the 30 citation labels behind the paper were AI-assistant-produced in single passes and confirmed case by case by the author, not independent human judgements.

## Source

Experiment: `AI-builds` daily `2026-10-09-disagreement-measurement`, author Jagadeeswara Rao Padala (GitHub Jagadeesh5045).
Write-up: repository preprint, not peer reviewed, DOI 10.5281/zenodo.25683486.
