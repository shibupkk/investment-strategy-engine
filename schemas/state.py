from typing import Annotated, List, Optional, Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field
import operator

# --- Pydantic Models for Deterministic LLM Outputs ---

class KeyMetric(BaseModel):
    metric_name: str = Field(..., description="Name of the financial metric (e.g., Revenue, Churn).")
    value: float = Field(..., description="Exact numerical value.")
    unit: str = Field(..., description="Unit (e.g., USD Millions, %).")
    source: str = Field(..., description="Origin of data (e.g., MCP Live API, Qdrant Internal Doc).")

class StrategyReport(BaseModel):
    company_name: str = Field(..., description="Target company name.")
    executive_summary: str = Field(..., description="High-level strategic synthesis.")
    metrics: List[KeyMetric] = Field(default_factory=list)
    risk_score: int = Field(..., ge=1, le=10, description="Risk rating from 1 (low) to 10 (critical).")
    recommendations: List[str] = Field(..., description="Actionable strategic steps.")

class SupervisorDecision(BaseModel):
    next_step: Literal["research", "analysis", "validate", "FINISH"]
    reasoning: str = Field(..., description="Why this agent is selected next.")

# --- LangGraph Shared State ---

class AgentState(TypedDict):
    query: str
    company_target: str
    research_data: Annotated[List[str], operator.add]
    rag_context: Annotated[List[str], operator.add]
    draft_report: Optional[StrategyReport]
    validation_status: Literal["pending", "approved", "rejected"]
    human_feedback: Optional[str]
    next_agent: str
