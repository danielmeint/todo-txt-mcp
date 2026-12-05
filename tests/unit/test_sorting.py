"""Unit tests for the sort_todos service method."""

from src.todo_txt_mcp.models.config import TodoMCPConfig
from src.todo_txt_mcp.services.todo_service import TodoService


def test_sort_todos_orders_active_by_priority(todo_service: TodoService):
    """Active todos are ordered A -> Z, with unprioritised todos last."""
    todo_service.add_todo("No priority task")
    todo_service.add_todo("C task", priority="C")
    todo_service.add_todo("A task", priority="A")
    todo_service.add_todo("B task", priority="B")

    ordered = todo_service.sort_todos()

    assert [todo.priority for todo in ordered] == ["A", "B", "C", None]


def test_sort_todos_places_completed_last(todo_service: TodoService):
    """Completed todos sink to the bottom of the list."""
    first = todo_service.add_todo("A task", priority="A")
    todo_service.add_todo("B task", priority="B")
    todo_service.complete_todo(first.id)

    ordered = todo_service.sort_todos()

    assert ordered[-1].completed is True
    assert ordered[0].priority == "B"


def test_sort_todos_persists_new_order(
    todo_service: TodoService, test_config: TodoMCPConfig
):
    """The sorted order is written back to the todo.txt file."""
    todo_service.add_todo("low priority", priority="C")
    todo_service.add_todo("high priority", priority="A")

    todo_service.sort_todos()

    lines = test_config.todo_file_path.read_text(encoding="utf-8").splitlines()
    assert lines[0].startswith("(A)")
    assert lines[1].startswith("(C)")

    # Reloading from disk preserves the sorted order
    todo_service.reload_from_file()
    reloaded = todo_service.list_todos()
    assert [todo.priority for todo in reloaded] == ["A", "C"]


def test_sort_todos_empty_list(todo_service: TodoService):
    """Sorting an empty list is a no-op."""
    assert todo_service.sort_todos() == []
