import asyncio
import json
from typing import Dict, Any
from agents.supervisor import supervisor_node
from agents.analysis_agent import analysis_node
from schemas.state import AgentState, StrategyReport


async def _run_eval_target(prompt_payload: Dict[str, Any]) -> Dict[str, Any]:
    target_node = prompt_payload.get("target_node", "supervisor")

    # Build a deterministic state snapshot from test variables
    state: AgentState = {
        "query": prompt_payload.get("query", ""),
        "company_target": prompt_payload.get("company_target", "Vertex Robotics"),
        "research_data": prompt_payload.get("research_data", []),
        "rag_context": prompt_payload.get("rag_context", []),
        "draft_report": (
            StrategyReport(**prompt_payload["draft_report"])
            if prompt_payload.get("draft_report")
            else None
        ),
        "validation_status": prompt_payload.get("validation_status", "pending"),
        "human_feedback": prompt_payload.get("human_feedback"),
        "next_agent": "",
    }

    if target_node == "supervisor":
        result = await supervisor_node(state)
        return {"output": json.dumps(result)}

    if target_node == "analysis":
        result = await analysis_node(state)
        report: StrategyReport = result["draft_report"]
        return {"output": report.model_dump_json()}

    return {"error": f"Unknown target_node: {target_node}"}


def call_api(prompt: str, options: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
    """Entry point invoked synchronously by Promptfoo."""
    payload = json.loads(prompt)
    return asyncio.run(_run_eval_target(payload))
