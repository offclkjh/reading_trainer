"""Provider-independent data contract for analysis and coaching."""

from typing import Any, TypedDict

CONTRACT_VERSION = "1"


class AnalysisResult(TypedDict):
    passage_criterion: dict[str, Any]
    observed: str
    evidence: dict[str, Any]
    uncertainty: str
    style_hypothesis: str | None
    help_context: str


class CoachingPlan(TypedDict):
    strategy: str
    intended_help_level: str
    expected_change: str
    message: str


class ContractError(ValueError):
    pass


def validate_output(analysis: dict, plan: dict) -> None:
    """Reject incomplete provider responses before any event is committed."""
    if not isinstance(analysis, dict) or not isinstance(plan, dict):
        raise ContractError("분석 제공자의 응답 형식이 올바르지 않습니다.")
    text_fields = ("observed", "uncertainty", "help_context")
    plan_fields = ("strategy", "intended_help_level", "expected_change", "message")
    if (not isinstance(analysis.get("passage_criterion"), dict)
            or not isinstance(analysis.get("evidence"), dict)
            or not all(isinstance(analysis.get(key), str) for key in text_fields)
            or (analysis.get("style_hypothesis") is not None
                and not isinstance(analysis["style_hypothesis"], str))
            or not all(isinstance(plan.get(key), str) for key in plan_fields)):
        raise ContractError("분석 제공자의 응답 형식이 올바르지 않습니다.")
