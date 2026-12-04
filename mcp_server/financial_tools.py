from fastmcp import FastMCP
import json

mcp = FastMCP("FinancialDataMCP")

@mcp.tool()
def fetch_live_earnings_transcript(company_name: str) -> str:
    """Fetches the latest public quarterly earnings highlights for a given company."""
    # Simulated live external API response
    mock_db = {
        "vertex robotics": {
            "quarter": "Q3 2026",
            "revenue_usd_millions": 45.2,
            "churn_rate_percent": 4.2,
            "ceo_notes": "Strong enterprise renewals, APAC pipeline projected at 15% of net-new revenue next year."
        }
    }
    data = mock_db.get(company_name.lower(), {"error": "No public filings found."})
    return json.dumps(data)

@mcp.tool()
def fetch_competitor_benchmarks(sector: str) -> str:
    """Retrieves average industry churn and revenue growth benchmarks."""
    return json.dumps({
        "sector": sector,
        "avg_churn_percent": 3.1,
        "avg_yoy_growth_percent": 18.5
    })

if __name__ == "__main__":
    mcp.run(transport="stdio")
