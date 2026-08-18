"""QA engine — technical + semantic checks before human review."""

from kt_qa_engine.checks import CheckResult, run_technical_qa, run_voice_qa

__all__ = ["CheckResult", "run_technical_qa", "run_voice_qa"]
__version__ = "0.1.0"
