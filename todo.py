#!/usr/bin/env python3
"""
todo.py — A SQLite port of tripleonard/todo-mysql
Usage: python3 todo.py <command> [args...]
"""

import sqlite3
import sys
import os
from datetime import datetime

DB_PATH = os.path.expanduser("~/.todo.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS list (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                priority     INTEGER,
                todo         TEXT,
                date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS done (
                id             INTEGER,
                priority       INTEGER,
                todo           TEXT,
                date_created   DATETIME,
                date_completed TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS help (
                command TEXT,
                purpose TEXT,
                example TEXT
            );
        """)

        # Seed help table if empty
        cur = conn.execute("SELECT COUNT(*) FROM help")
        if cur.fetchone()[0] == 0:
            conn.executemany("INSERT INTO help(command, purpose, example) VALUES (?, ?, ?)", [
                ("new",      "add a new todo",                                      "todo.py new 1 'buy milk @errand #home'"),
                ("list",     "list all open todos by priority",                    "todo.py list"),
                ("filter",   "list todos with a specific context/project/person",  "todo.py filter @errand"),
                ("do",       "mark todo complete and archive it",                  "todo.py do 14"),
                ("done",     "list the most recent 20 completed items",            "todo.py done"),
                ("pri",      "change priority of an item (id, new priority)",      "todo.py pri 1 2"),
                ("append",   "add text to the end of a todo",                      "todo.py append 23 ' something at the end'"),
                ("prepend",  "add text to the beginning of a todo",                "todo.py prepend 23 'something at the beginning '"),
                ("export",   "export task list to a text file",                    "todo.py export ~/todo.txt"),
                ("find",     "search completed tasks by keyword",                  "todo.py find apple"),
                ("help",     "show this help",                                     "todo.py help"),
            ])


# ── Commands ────────────────────────────────────────────────────────────────

def cmd_new(priority: int, todo: str):
    """Add a new todo."""
    with get_conn() as conn:
        conn.execute("INSERT INTO list(priority, todo) VALUES (?, ?)", (priority, todo))
    print(f"Added: [{priority}] {todo}")


def cmd_list():
    """List all open todos ordered by priority then date."""
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, priority, todo FROM list ORDER BY priority, date_created DESC"
        ).fetchall()
    if not rows:
        print("No todos!")
        return
    _print_table(["id", "priority", "todo"], rows)


def cmd_filter(term: str):
    """List todos matching a context (@), project (#), or person (\\)."""
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, priority, todo FROM list WHERE todo LIKE ? ORDER BY priority",
            (f"%{term}%",)
        ).fetchall()
    if not rows:
        print(f"No todos matching '{term}'")
        return
    _print_table(["id", "priority", "todo"], rows)


def cmd_do(id_in: int):
    """Mark a todo complete: archive it to done and remove from list."""
    with get_conn() as conn:
        row = conn.execute(
            "SELECT id, priority, todo, date_created FROM list WHERE id = ?", (id_in,)
        ).fetchone()
        if not row:
            print(f"No todo with id {id_in}")
            return
        conn.execute(
            "INSERT INTO done(id, priority, todo, date_created) VALUES (?, ?, ?, ?)",
            (row["id"], row["priority"], row["todo"], row["date_created"])
        )
        conn.execute("DELETE FROM list WHERE id = ?", (id_in,))
    print(f"Completed: {row['todo']}")


def cmd_done():
    """List the 20 most recently completed todos."""
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, priority, todo, date_completed FROM done ORDER BY date_completed DESC LIMIT 20"
        ).fetchall()
    if not rows:
        print("Nothing done yet!")
        return
    _print_table(["id", "priority", "todo", "date_completed"], rows)


def cmd_pri(id_in: int, priority_in: int):
    """Change the priority of a todo."""
    with get_conn() as conn:
        conn.execute("UPDATE list SET priority = ? WHERE id = ?", (priority_in, id_in))
    print(f"Updated priority of #{id_in} to {priority_in}")


def cmd_append(id_in: int, text: str):
    """Append text to the end of a todo."""
    with get_conn() as conn:
        row = conn.execute("SELECT todo FROM list WHERE id = ?", (id_in,)).fetchone()
        if not row:
            print(f"No todo with id {id_in}")
            return
        new_text = row["todo"] + text
        conn.execute("UPDATE list SET todo = ? WHERE id = ?", (new_text, id_in))
    print(f"Updated: {new_text}")


def cmd_prepend(id_in: int, text: str):
    """Prepend text to the beginning of a todo."""
    with get_conn() as conn:
        row = conn.execute("SELECT todo FROM list WHERE id = ?", (id_in,)).fetchone()
        if not row:
            print(f"No todo with id {id_in}")
            return
        new_text = text + row["todo"]
        conn.execute("UPDATE list SET todo = ? WHERE id = ?", (new_text, id_in))
    print(f"Updated: {new_text}")


def cmd_export(path: str = "~/todo.txt"):
    """Export the todo list to a plain text file."""
    path = os.path.expanduser(path)
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT priority, todo FROM list ORDER BY priority"
        ).fetchall()
    with open(path, "w") as f:
        for row in rows:
            f.write(f"{row['priority']}\t{row['todo']}\n")
    print(f"Exported {len(rows)} todos to {path}")


def cmd_find(term: str):
    """Search completed todos by keyword."""
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, priority, todo, date_completed FROM done WHERE todo LIKE ? ORDER BY date_completed",
            (f"%{term}%",)
        ).fetchall()
    if not rows:
        print(f"No completed todos matching '{term}'")
        return
    _print_table(["id", "priority", "todo", "date_completed"], rows)


def cmd_help():
    """Show available commands."""
    with get_conn() as conn:
        rows = conn.execute("SELECT command, purpose, example FROM help").fetchall()
    _print_table(["command", "purpose", "example"], rows)


# ── Helpers ──────────────────────────────────────────────────────────────────

def _print_table(headers, rows):
    data = [list(headers)] + [list(r) for r in rows]
    widths = [max(len(str(cell)) for cell in col) for col in zip(*data)]
    sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    fmt = "| " + " | ".join(f"{{:<{w}}}" for w in widths) + " |"
    print(sep)
    print(fmt.format(*headers))
    print(sep)
    for row in rows:
        print(fmt.format(*[str(c) if c is not None else "" for c in row]))
    print(sep)


# ── Entrypoint ───────────────────────────────────────────────────────────────

COMMANDS = {
    "new":     (cmd_new,     2, "new <priority> <todo text>"),
    "list":    (cmd_list,    0, "list"),
    "filter":  (cmd_filter,  1, "filter <term>"),
    "do":      (cmd_do,      1, "do <id>"),
    "done":    (cmd_done,    0, "done"),
    "pri":     (cmd_pri,     2, "pri <id> <priority>"),
    "append":  (cmd_append,  2, "append <id> <text>"),
    "prepend": (cmd_prepend, 2, "prepend <id> <text>"),
    "export":  (cmd_export,  0, "export [path]"),   # path is optional
    "find":    (cmd_find,    1, "find <term>"),
    "help":    (cmd_help,    0, "help"),
}

def main():
    init_db()

    args = sys.argv[1:]
    if not args:
        cmd_help()
        return

    cmd = args[0].lower()
    if cmd not in COMMANDS:
        print(f"Unknown command: '{cmd}'. Run 'todo.py help' for usage.")
        sys.exit(1)

    fn, nargs, usage = COMMANDS[cmd]
    rest = args[1:]

    try:
        if cmd == "new":
            fn(int(rest[0]), " ".join(rest[1:]))
        elif cmd in ("do", "pri", "append", "prepend"):
            if cmd == "pri":
                fn(int(rest[0]), int(rest[1]))
            elif cmd in ("append", "prepend"):
                fn(int(rest[0]), " ".join(rest[1:]))
            else:
                fn(int(rest[0]))
        elif cmd == "export":
            fn(rest[0]) if rest else fn()
        elif nargs == 1:
            fn(rest[0])
        else:
            fn()
    except (IndexError, ValueError):
        print(f"Usage: todo.py {usage}")
        sys.exit(1)


if __name__ == "__main__":
    main()
