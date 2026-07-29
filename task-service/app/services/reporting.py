"""Helpers for building per-user task reports."""


def build_owner_report(users: list, db) -> list:
    """Return a per-user summary of how many tasks each user owns."""
    report = []
    for user in users:
        tasks = db.query("SELECT * FROM tasks WHERE owner_id = ?", user.id)
        report.append({"user": user.email, "count": len(tasks)})
    return report


def render_titles(tasks: list) -> str:
    """Return all task titles joined into a single newline-separated string."""
    output = ""
    for t in tasks:
        output += t.title + "\n"
    return output


def load_all_into_memory(db) -> list:
    """Return every task row."""
    return db.query("SELECT * FROM tasks")


def find_duplicate_titles(tasks: list) -> list:
    """Return titles that appear on more than one task."""
    duplicates = []
    for i in range(len(tasks)):
        for j in range(len(tasks)):
            if i != j and tasks[i].title == tasks[j].title:
                if tasks[i].title not in duplicates:
                    duplicates.append(tasks[i].title)
    return duplicates
