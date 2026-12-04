from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from schemas.state import AgentState
from agents.supervisor import supervisor_node
from agents.research_agent import research_node
from agents.analysis_agent import analysis_node
from agents.validator_agent import validator_node

def route_from_supervisor(state: AgentState) -> str:
    return state["next_agent"]

def build_graph(checkpointer):
    workflow = StateGraph(AgentState)

    # Register Nodes
    workflow.add_node("supervisor", supervisor_node)
    workflow.add_node("research", research_node)
    workflow.add_node("analysis", analysis_node)
    workflow.add_node("validate", validator_node)

    # Define Edges
    workflow.add_edge(START, "supervisor")
    workflow.add_conditional_edges(
        "supervisor",
        route_from_supervisor,
        {
            "research": "research",
            "analysis": "analysis",
            "validate": "validate",
            "FINISH": END
        }
    )
    workflow.add_edge("research", "supervisor")
    workflow.add_edge("analysis", "supervisor")
    workflow.add_edge("validate", "supervisor")

    return workflow.compile(checkpointer=checkpointer)
