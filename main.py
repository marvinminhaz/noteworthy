import sqlite3
from pathlib import Path

db_path = Path("./database/notes.db")
db_path.parent.mkdir(parents=True, exist_ok=True)

while True:
    operation: str = input(
        "Enter (i) for input, (o) to read, (q) to quit (d) to delete: "
    ).strip()

    if operation in ("q", "Q"):
        break
    elif not operation in ("i", "I", "o", "O", "d", "D"):
        print("Invalid operation")
    else:
        if operation in ("i", "I"):
            title: str = input("Enter file title: ").strip()
            content: str = input("Enter file contents: ").strip()

            with sqlite3.connect(db_path) as con:
                cur = con.cursor()
                cur.executescript("""
                    CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY NOT NULL,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL
                    )
                """)
                if title and content:
                    cur.execute(
                        "INSERT INTO notes (title, content) VALUES (?,?)",
                        (title, content),
                    )

                con.commit()
        elif operation in ("o", "O"):
            with sqlite3.connect(db_path) as con:
                cur = con.cursor()
                cur.execute("SELECT * FROM notes ORDER BY id")
                saved = cur.fetchall()

            if not saved:
                print("No notes found.")
            else:
                for note_id, title, content in saved:
                    print(f"""
                            {note_id}. Title:[{title}]
                            Content[{content}]
                            """)
        elif operation in ("d", "D"):
            with sqlite3.connect(db_path) as con:
                cur = con.cursor()
                cur.execute("SELECT * FROM notes ORDER BY id")
                saved = cur.fetchall()

                if not saved:
                    print("No notes found")
                else:
                    for note_id, title, content in saved:
                        print(f"""
                                {note_id}. Title:[{title}]
                                Content[{content}]
                                """)
                    try:
                        to_remove: int = int(input("Enter the id to delete: ").strip())
                    except ValueError:
                        print("Entered id not valid")

                    else:
                        cur.execute("SELECT id FROM notes")
                        valid_ids = {row[0] for row in cur.fetchall()}
                        if to_remove in valid_ids:
                            cur.execute("DELETE FROM notes WHERE id = ?", (to_remove,))
                            print(f"Deleted note {to_remove}")
                        else:
                            print("Note id not found")
