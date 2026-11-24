import sqlite3


class HistoryStore:
    def __init__(self, path: str = ":memory:") -> None:
        self.connection = sqlite3.connect(path)
        self.connection.execute("create table if not exists preferences (name text primary key, value text)")

    def set_preference(self, name: str, value: str) -> None:
        self.connection.execute("insert or replace into preferences values (?, ?)", (name, value))
        self.connection.commit()

    def get_preference(self, name: str) -> str | None:
        row = self.connection.execute("select value from preferences where name = ?", (name,)).fetchone()
        return row[0] if row else None
