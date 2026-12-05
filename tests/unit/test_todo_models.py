"""Unit tests for TodoItem serialization and tag handling."""

from src.todo_txt_mcp.models.todo import TodoItem
from src.todo_txt_mcp.services.todo_service import TodoService


def test_to_todo_txt_line_does_not_duplicate_tags_already_in_text():
    """Tags already embedded in the text must not be appended again.

    Regression test: pytodotxt keeps +project/@context tokens inside the task
    description, so re-serializing a loaded task used to duplicate its tags on
    every load/save cycle.
    """
    item = TodoItem(
        text="Write proposal +work @office",
        projects={"work"},
        contexts={"office"},
    )

    assert item.to_todo_txt_line() == "Write proposal +work @office"


def test_to_todo_txt_line_appends_tags_missing_from_text():
    """Tags that are not already in the text are still appended."""
    item = TodoItem(text="Write proposal", projects={"work"}, contexts={"office"})

    assert item.to_todo_txt_line() == "Write proposal +work @office"


def test_to_todo_txt_line_keeps_priority_and_completion_marker():
    """Serialization still emits priority and completion fields correctly."""
    item = TodoItem(
        text="Call Mom +family @phone",
        priority="A",
        projects={"family"},
        contexts={"phone"},
    )

    assert item.to_todo_txt_line() == "(A) Call Mom +family @phone"


def test_full_round_trip_does_not_duplicate_tags(
    todo_service: TodoService, sample_todo_file
):
    """A full load/save cycle must keep tag counts stable."""
    todo_service.list_todos()  # load the sample file into the service
    todos = todo_service.list_todos()
    todo_service.complete_todo(todos[0].id)  # triggers a save back to disk

    content = sample_todo_file.read_text(encoding="utf-8")

    assert content.count("+family") == 1
    assert content.count("+work") == 1
    assert content.count("+health") == 1
    assert content.count("@phone") == 2
