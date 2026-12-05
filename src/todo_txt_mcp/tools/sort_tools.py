"""MCP tool for sorting the todo list."""

from typing import Any

from mcp.server.fastmcp import FastMCP

from ..services.todo_service import TodoService


def register_sort_tools(mcp: FastMCP, todo_service: TodoService) -> None:
    """Register sorting tools with the MCP server."""

    @mcp.tool()
    def sort_todos() -> dict[str, Any]:
        """
        Sort the todo list by priority and save the new order.

        Active todos are ordered by priority (A-Z) with unprioritised todos
        last; ties are broken by creation date (oldest first). Completed todos
        are placed at the end. The new order is written back to the todo.txt
        file.

        Returns:
            Dictionary containing the number of todos and the new order.
        """
        try:
            todos = todo_service.sort_todos()

            return {
                "success": True,
                "count": len(todos),
                "message": f"Sorted {len(todos)} todos by priority",
                "todos": [
                    {
                        "id": todo.id,
                        "text": todo.text,
                        "completed": todo.completed,
                        "priority": todo.priority,
                        "creation_date": (
                            todo.creation_date.isoformat()
                            if todo.creation_date
                            else None
                        ),
                        "completion_date": (
                            todo.completion_date.isoformat()
                            if todo.completion_date
                            else None
                        ),
                        "projects": sorted(todo.projects),
                        "contexts": sorted(todo.contexts),
                        "todo_txt_line": todo.to_todo_txt_line(),
                    }
                    for todo in todos
                ],
            }

        except Exception as e:
            return {"error": f"Failed to sort todos: {str(e)}"}
