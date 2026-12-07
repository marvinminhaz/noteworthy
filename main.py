import sqlite3
from pathlib import Path
from typing import Any

db_path = Path("./database/notes.db")
db_path.parent.mkdir(parents=True, exist_ok=True)


def sqlops(db_path: Path, operation: str, script: str, params: tuple = ()) -> Any:
    # if operation == "input":
    try:
        with sqlite3.connect(db_path) as con:
            cur = con.cursor()
            cur.execute(script, params)
            if operation == "new":
                return None
            elif operation == "input":
                return cur.lastrowid
            elif operation == "output":
                saved = cur.fetchall()
                return saved
            elif operation == "id_check":
                valid_ids = [valid_id[0] for valid_id in cur.fetchall()]
                return valid_ids
            elif operation == "delete":
                return f"Deleted note: {params[0]}"
    except OSError:
        print(f"Failed to execute {script}, database not accessible.")


iter_no = 0
while True:
    if iter_no == 0:
        sqlops(
            db_path=db_path,
            operation="new",
            script="""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY NOT NULL,
                title TEXT NOT NULL,
                content TEXT NOT NULL
            )
            """,
        )
        print("Initialized storage...")
    operation: str = input(
        "Enter (i) for input, (o) to read, (q) to quit, (d) to delete: "
    ).strip()
    if operation in ("q", "Q"):
        iter_no = 0
        break
    elif operation in ("i", "I"):
        title: str = input("Enter note title: ").strip()
        content: str = input("Enter note content: ").strip()
        params: tuple[str, str] = (title, content)
        script: str = """
            INSERT INTO notes (title, content) VALUES (?,?)
        """
        result = sqlops(db_path, "input", script, params)
        print(f"inserted note with id: {result}")
        iter_no += 1
    elif operation in ("o", "O"):
        result = sqlops(
            db_path=db_path, operation="output", script="SELECT * FROM notes"
        )
        for id, title, content in result:
            print(f"{id}. {title}\n {content}")
        iter_no += 1
    elif operation in ("d", "D"):
        result = sqlops(
            db_path=db_path, operation="output", script="SELECT * FROM notes"
        )
        for id, title, content in result:
            print(f"{id}. {title}\n {content}")
        while True:
            try:
                to_remove: int = int(input("Enter the id to delete: ").strip())
                valid_ids = sqlops(
                    db_path=db_path,
                    operation="id_check",
                    script="""
                    SELECT id FROM notes
                    """,
                )
                if to_remove in valid_ids:
                    result = sqlops(
                        db_path=db_path,
                        operation="delete",
                        script="DELETE FROM notes WHERE id = ?",
                        params=(to_remove,),
                    )
                    print(result)
                else:
                    print("Not a valid id")
                    continue
                break
            except ValueError:
                print("Please enter a valid note id")

        iter_no += 1
    else:
        print("Enter a valid option")
