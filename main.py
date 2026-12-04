import asyncio
from dotenv import load_dotenv
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.types import Command
from graph.workflow import build_graph

load_dotenv()

async def run_engine():
    async with AsyncSqliteSaver.from_conn_string("agent_checkpoints.db") as checkpointer:
        app = build_graph(checkpointer)
        config = {"configurable": {"thread_id": "strategy-run-001"}}

        initial_state = {
            "query": "Evaluate Q3 performance, churn risks, and APAC expansion strategy.",
            "company_target": "Vertex Robotics",
            "research_data": [],
            "rag_context": [],
            "draft_report": None,
            "validation_status": "pending",
            "human_feedback": None,
            "next_agent": ""
        }

        print("🚀 Starting Autonomous Investment & Market Strategy Engine...")
        async for event in app.astream(initial_state, config=config):
            pass

        # Check if graph paused at Human-in-the-Loop interrupt
        snapshot = await app.aget_state(config)
        if snapshot.next:
            print("\n⏸️ WORKFLOW PAUSED FOR HUMAN APPROVAL")
            interrupt_payload = snapshot.tasks[0].interrupts[0].value
            print(f"Alert: {interrupt_payload['alert']}")
            print(f"Risk Score: {interrupt_payload['risk_score']}/10")
            print(f"Summary: {interrupt_payload['summary']}")

            choice = input("\nApprove report? (y/n): ").strip().lower()
            resume_data = (
                {"approved": True}
                if choice == "y"
                else {"approved": False, "feedback": "Add stronger mitigation for EU supply chain delays."}
            )

            print("\n▶️ Resuming LangGraph execution...")
            async for event in app.astream(Command(resume=resume_data), config=config):
                pass

        # Print Final Validated Output
        final_state = await app.aget_state(config)
        final_report = final_state.values.get("draft_report")
        if final_report:
            print("\n" + "=" * 60)
            print(f"FINAL STRATEGY REPORT: {final_report.company_name}")
            print("=" * 60)
            print(f"Executive Summary:\n{final_report.executive_summary}\n")
            print("Key Metrics:")
            for m in final_report.metrics:
                print(f"  - {m.metric_name}: {m.value} {m.unit} [{m.source}]")
            print("\nStrategic Recommendations:")
            for idx, rec in enumerate(final_report.recommendations, 1):
                print(f"  {idx}. {rec}")

if __name__ == "__main__":
    asyncio.run(run_engine())
