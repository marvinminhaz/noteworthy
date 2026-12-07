import sqlite3
from pathlib import Path
from typing import Any

DB_PATH = Path("./database/notes.db")
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


# HELPER FUNCTIONS
def init_db() -> None:
    with sqlite3.connect(DB_PATH) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY NOT NULL,
                title TEXT NOT NULL,
                content TEXT NOT NULL
                )
            """)


def fetch_notes() -> list[Any]:
    with sqlite3.connect(DB_PATH) as con:
        cur = con.execute("SELECT * FROM notes")
        return cur.fetchall()


def insert_note(title: str, content: str) -> int|None:
    with sqlite3.connect(DB_PATH) as con:
        cur = con.execute(
            "INSERT INTO notes (title, content) VALUES (?,?)", (title, content)
        )
        return cur.lastrowid


def check_id() -> list[Any]:
    with sqlite3.connect(DB_PATH) as con:
        cur = con.execute("SELECT id FROM notes")
        valid_ids = [note_id[0] for note_id in cur.fetchall()]
        return valid_ids


def delete_note(note_id: int) -> int:
    with sqlite3.connect(DB_PATH) as con:
        cur = con.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        return cur.rowcount


# MAIN FUNCTION
init_db()
while True:
    operation: str = input(
        "Enter (i) for input, (o) to read, (q) to quit, (d) to delete: "
    ).strip()

    if operation in ("q", "Q"):
        break
    elif operation in ("i", "I"):
        title: str = input("Enter note title: ").strip()
        content: str = input("Enter note content: ").strip()

        if title and content:
            try:
                note_id:int|None = insert_note(title, content)
                print(f"Inserted note: {note_id}")
            except sqlite3.Error:
                print("Note entry failed")
        else:
            print("Please enter valid note title & content")

    elif operation in ("o", "O"):
        try:
            notes = fetch_notes()
            for note_id, title, content in notes:
                print(f"{note_id}. {title}\n {content}")
        except sqlite3.Error:
            print("Retrieval failed")
    elif operation in ("d", "D"):
        notes: list[Any] = fetch_notes()
        for note_id, title, content in notes:
            print(f"{note_id}. {title}\n{content}")

        while True:
            try:
                to_remove: str|int = (
                    input("Enter a note id to delete or (q) to quit: ").strip().lower()
                )
                if to_remove != "q":
                    to_remove = int(to_remove)
                    valid_ids: list[Any]= check_id()
                    if to_remove in valid_ids:
                        delete_note(to_remove)
                        print(f"Deleted note {to_remove}")

                    else:
                        print("Enter a valid note id to delete")
                        continue
                    break
                elif to_remove == "q":
                    break
            except ValueError:
                print("Enter a valid note id to delete")
