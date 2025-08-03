from mcp.server.fastmcp import FastMCP
from typing import List, Dict
import sqlalchemy
from sqlalchemy import text

# MCP Server setup
mcp = FastMCP("PostgresQueryAssistant")

# PostgreSQL connection
DATABASE_URL = "postgresql+psycopg://postgres:postgres@localhost:5432/employee_db"
engine = sqlalchemy.create_engine(DATABASE_URL)

# Tool to query employee data
@mcp.tool()
def run_query(sql: str) -> List[Dict]:
    """
    Run a custom SELECT query on the employees table.
    Only SELECT statements are allowed for safety.
    """
    sql = sql.strip().lower()
    if not sql.startswith("select"):
        return [{"error": "Only SELECT queries are allowed."}]

    with engine.connect() as conn:
        try:
            result = conn.execute(text(sql))
            rows = [dict(row._mapping) for row in result]
            return rows
        except Exception as e:
            return [{"error": str(e)}]

# Optional: Greeting
@mcp.resource("greeting://{name}")
def greeting(name: str) -> str:
    return f"Hello, {name}! You can run SQL queries against your local employee database."

if __name__ == "__main__":
    mcp.run()

