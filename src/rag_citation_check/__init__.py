"""rag-citation-check: deterministic citation checking for RAG answers."""

from .core import DEFAULT_THRESHOLD, ClaimResult, Report, check, check_claim

__all__ = ["DEFAULT_THRESHOLD", "ClaimResult", "Report", "check", "check_claim"]
__version__ = "0.1.0"
