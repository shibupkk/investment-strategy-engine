from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from schemas.state import AgentState, StrategyReport
from vectordb.qdrant_client import InternalKnowledgeStore

llm = ChatOpenAI(model="gpt-4o", temperature=0)

async def analysis_node(state: AgentState) -> dict:
    print("📊 [Analysis Agent] Querying Qdrant Vector DB & synthesizing report...")
    store = InternalKnowledgeStore()
    await store.initialize_and_seed()

    rag_hits = await store.search(f"{state['company_target']} {state['query']}")

    combined_context = (
        f"Target Company: {state['company_target']}\n"
        f"External Research (MCP):\n" + "\n".join(state.get("research_data", [])) + "\n\n"
        f"Internal Knowledge (Qdrant RAG):\n" + "\n".join(rag_hits) + "\n\n"
        f"Human Feedback to Address: {state.get('human_feedback') or 'None'}"
    )

    structured_llm = llm.with_structured_output(StrategyReport)
    report: StrategyReport = await structured_llm.ainvoke([
        SystemMessage(content="Synthesize all internal and external data into a strict StrategyReport."),
        HumanMessage(content=combined_context)
    ])

    print(f"✅ [Analysis Agent] Report drafted. Calculated Risk Score: {report.risk_score}/10")
    return {
        "rag_context": rag_hits,
        "draft_report": report
    }
