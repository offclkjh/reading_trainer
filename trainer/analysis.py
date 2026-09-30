"""Replaceable analysis boundary. No external model is called here."""

from typing import Protocol

from .contracts import AnalysisResult, CoachingPlan


class AnalysisProvider(Protocol):
    provider_id: str
    model_id: str
    prompt_version: str

    def analyze(self, passage: dict, submission: dict, session_history: list[dict], learner_history: list[dict]) -> tuple[AnalysisResult, CoachingPlan]:
        """Return (student analysis, coaching plan) using the common contract.

        learner_history contains earlier sessions only, in event order.
        """


class DemoAnalyzer:
    """Honest offline demonstration: requests a cited explanation, makes no ability claim."""

    provider_id = "local-demo"
    model_id = "rule-demo-1"
    prompt_version = "demo-1"

    def analyze(self, passage: dict, submission: dict, session_history: list[dict], learner_history: list[dict]) -> tuple[AnalysisResult, CoachingPlan]:
        answer = submission["answer"].strip()
        if not answer:
            observation = "답안이 비어 있어 현재 이해를 판단하기 어렵습니다."
            uncertainty = "필기만으로 사고과정이나 이해 수준을 확정할 수 없습니다."
        else:
            observation = "답안을 제출했습니다. 이 데모는 답의 의미나 정오를 자동 판정하지 않습니다."
            uncertainty = "답안과 필기의 해석은 사람 또는 향후 연결할 분석 모델의 검토가 필요합니다."
        prior_submissions = [event for event in session_history if event["kind"] == "submission"]
        analysis: AnalysisResult = {
            "passage_criterion": passage["rubric"],
            "observed": observation,
            "evidence": {"answer": answer, "stroke_count": len(submission["strokes"]), "note": submission["note"]},
            "uncertainty": uncertainty,
            "style_hypothesis": None,
            "help_context": "independent" if not prior_submissions else "after_coaching",
        }
        plan: CoachingPlan = {
            "strategy": "지문 근거를 다시 찾아 설명하기",
            "intended_help_level": "질문",
            "expected_change": "답과 지문의 근거를 연결해 다시 검토하기",
            "message": "답의 근거가 되는 문장을 지문에서 찾아 표시해 보세요. 그 문장이 답의 어느 부분을 뒷받침하나요?",
        }
        return analysis, plan
