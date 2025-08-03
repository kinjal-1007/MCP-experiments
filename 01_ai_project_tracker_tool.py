from mcp.server.fastmcp import FastMCP
from typing import List, Dict
import sqlalchemy
from sqlalchemy import text
from datetime import datetime

# MCP Server setup
mcp = FastMCP("ProjectTracker")

# PostgreSQL connection
DATABASE_URL = "postgresql+psycopg://postgres:postgres@localhost:5432/project_tracker"
engine = sqlalchemy.create_engine(DATABASE_URL, echo=False)

# Add a new project
@mcp.tool()
def add_project(name: str, description: str = "") -> str:
    """
    Add a new project with name and optional description.
    """
    with engine.begin() as conn:
        conn.execute(
            text("""
                INSERT INTO projects (name, description)
                VALUES (:name, :desc)
            """),
            {"name": name, "desc": description}
        )
    return f"✅ Project '{name}' added."

# Add a task to a project
@mcp.tool()
def add_task(project_id: int, title: str, category: str, due_date: str) -> str:
    """
    Add a task to a project.
    category: 'daily' or 'monthly'
    due_date: YYYY-MM-DD
    """
    if category not in ("daily", "monthly"):
        return "❌ Category must be 'daily' or 'monthly'."

    with engine.begin() as conn:
        conn.execute(
            text("""
                INSERT INTO tasks (project_id, title, category, due_date)
                VALUES (:pid, :title, :cat, :due)
            """),
            {"pid": project_id, "title": title, "cat": category, "due": due_date}
        )
    return f"📝 Task '{title}' added to project {project_id}."

# Update task progress or status
@mcp.tool()
def update_task(task_id: int, status: str = None, progress_note: str = "") -> str:
    """
    Update a task's status and/or add a progress note.
    Status must be one of: pending, in-progress, done.
    """
    valid = {"pending", "in-progress", "done"}
    if status and status not in valid:
        return f"❌ Invalid status '{status}'. Use one of: {', '.join(valid)}."

    fields = []
    params = {"tid": task_id, "updated": datetime.now()}

    if status:
        fields.append("status = :status")
        params["status"] = status
    if progress_note:
        fields.append("progress_note = :note")
        params["note"] = progress_note

    if not fields:
        return "⚠️ No updates provided."

    set_clause = ", ".join(fields + ["updated_at = :updated"])

    with engine.begin() as conn:
        conn.execute(
            text(f"UPDATE tasks SET {set_clause} WHERE id = :tid"),
            params
        )
    return f"✅ Task {task_id} updated."

# Attach GitHub URL to a project
@mcp.tool()
def update_github(project_id: int, github_url: str) -> str:
    if "github.com" not in github_url:
        return "❌ Must be a valid GitHub URL."

    with engine.begin() as conn:
        conn.execute(
            text("""
                UPDATE projects
                SET github_url = :url
                WHERE id = :pid
            """),
            {"url": github_url, "pid": project_id}
        )
    return f"🔗 GitHub link updated for project {project_id}."

# View project tasks
@mcp.tool()
def view_tasks(project_id: int) -> List[Dict]:
    with engine.connect() as conn:
        result = conn.execute(
            text("""
                SELECT id, title, category, status, due_date, progress_note
                FROM tasks
                WHERE project_id = :pid
                ORDER BY due_date
            """),
            {"pid": project_id}
        )
        return [dict(row._mapping) for row in result]

# List all projects
@mcp.tool()
def list_projects() -> List[Dict]:
    with engine.connect() as conn:
        result = conn.execute(
            text("""
                SELECT id, name, github_url, created_at
                FROM projects
                ORDER BY created_at DESC
            """)
        )
        return [dict(row._mapping) for row in result]

# Optional resource
@mcp.resource("greeting://{name}")
def greet(name: str) -> str:
    return f"Hi {name}, I'm ready to help you track your projects and tasks!"

if __name__ == "__main__":
    mcp.run()

