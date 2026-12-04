from langgraph.types import interrupt
from schemas.state import AgentState

async def validator_node(state: AgentState) -> dict:
    report = state.get("draft_report")
    if not report:
        return {"validation_status": "rejected"}

    print(f"🛡️ [Validator Agent] Auditing report (Risk Score: {report.risk_score}/10)...")

    # Guardrail: Trigger Human-in-the-Loop if risk score >= 6
    if report.risk_score >= 6:
        human_decision = interrupt({
            "alert": "High Risk Strategy Report Requires Executive Approval",
            "company": report.company_name,
            "risk_score": report.risk_score,
            "summary": report.executive_summary
        })

        if human_decision.get("approved"):
            print("✅ [Validator Agent] Human executive approved the report.")
            return {"validation_status": "approved", "human_feedback": None}
        else:
            feedback = human_decision.get("feedback", "Revise risk mitigation steps.")
            print(f"❌ [Validator Agent] Rejected by human. Feedback: {feedback}")
            return {"validation_status": "rejected", "human_feedback": feedback}

    print("✅ [Validator Agent] Low risk score. Auto-approved.")
    return {"validation_status": "approved"}
