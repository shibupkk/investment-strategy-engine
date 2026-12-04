import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from schemas.state import AgentState

async def research_node(state: AgentState) -> dict:
    print("🔍 [Research Agent] Connecting to Financial MCP Server...")
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["mcp_server/financial_tools.py"]
    )

    collected_notes = []
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # Call MCP Tool 1: Live Earnings
            earnings_res = await session.call_tool(
                "fetch_live_earnings_transcript",
                arguments={"company_name": state["company_target"]}
            )
            collected_notes.append(f"MCP Live Earnings: {earnings_res.content[0].text}")

            # Call MCP Tool 2: Sector Benchmarks
            bench_res = await session.call_tool(
                "fetch_competitor_benchmarks",
                arguments={"sector": "Enterprise Robotics"}
            )
            collected_notes.append(f"MCP Benchmarks: {bench_res.content[0].text}")

    print("✅ [Research Agent] External MCP data retrieved.")
    return {"research_data": collected_notes}
