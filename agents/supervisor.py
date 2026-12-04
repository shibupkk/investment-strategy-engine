from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from schemas.state import AgentState, SupervisorDecision

llm = ChatOpenAI(model="gpt-4o", temperature=0)

async def supervisor_node(state: AgentState) -> dict:
    system_prompt = (
        "You are the Lead Strategy Supervisor. Coordinate your team to answer the user's investment query.\n"
        "Available workers:\n"
        "- 'research': Fetches live external financial metrics via MCP tools.\n"
        "- 'analysis': Queries internal Qdrant vector DB and drafts the structured StrategyReport.\n"
        "- 'validate': Reviews risk scores and triggers Human-in-the-Loop approval.\n"
        "- 'FINISH': Concludes workflow once draft_report exists and validation_status is 'approved'.\n\n"
        "Follow logical order: research -> analysis -> validate -> FINISH."
    )

    state_summary = (
        f"User Query: {state['query']}\n"
        f"Research Items Collected: {len(state.get('research_data', []))}\n"
        f"RAG Items Collected: {len(state.get('rag_context', []))}\n"
        f"Draft Report Ready: {state.get('draft_report') is not None}\n"
        f"Validation Status: {state.get('validation_status', 'pending')}\n"
        f"Human Feedback: {state.get('human_feedback') or 'None'}"
    )

    structured_llm = llm.with_structured_output(SupervisorDecision)
    decision: SupervisorDecision = await structured_llm.ainvoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=state_summary)
    ])

    print(f"\n🧭 [Supervisor] Routing to -> {decision.next_step.upper()} ({decision.reasoning})")
    return {"next_agent": decision.next_step}
