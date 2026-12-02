from typing import Literal
from pydantic import BaseModel, Field, field_validator


class TriageResult(BaseModel):
    intent: str = Field(description="Short customer issue category")
    urgency: Literal["low", "medium", "high", "critical"]
    sentiment: Literal["positive", "neutral", "negative", "angry"]
    summary: str = Field(description="One or two sentence summary of the issue")
    needs_human: bool
    recommended_agent: Literal["knowledge", "investigation", "human"]
    reason: str = Field(description="Brief reason for the recommended route")


class ResolutionPlan(BaseModel):
    objective: str = Field(description="Desired customer-support resolution outcome")
    steps: list[str] = Field(description="Ordered, practical steps for resolving the case")
    required_checks: list[str] = Field(description="Checks support staff must perform")
    customer_reply_approach: str = Field(description="Tone and key points for customer response")
    escalation_trigger: str = Field(description="Condition that requires human escalation")
    approval_required: bool = Field(description="True when a human must approve before any external action")


class ResponseVariation(BaseModel):
    label: str = Field(description="Short name for this response option")
    text: str = Field(description="Ready-to-send customer-facing response")


class AgentContent(BaseModel):
    agent: Literal["knowledge", "investigation", "human"]
    content_title: str
    customer_facing_answer: str
    recommended_actions: list[str]
    response_variations: list[ResponseVariation]
    missing_information: list[str]
    handoff_summary: str
    confidence_note: str
    decision_trace: list[str] = Field(default_factory=list)

    @field_validator("response_variations")
    @classmethod
    def require_three_variations(cls, value):
        if len(value) != 3:
            raise ValueError("Exactly three response variations are required")
        if any(not item.text.strip() for item in value):
            raise ValueError("Response variations must not be empty")
        return value


class QualityReview(BaseModel):
    score: int = Field(ge=1, le=10)
    needs_revision: bool
    findings: list[str]
    improvement_instructions: list[str]
