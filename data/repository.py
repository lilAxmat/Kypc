"""Слой доступа к данным (SQLite)."""
import sqlite3
from contextlib import closing

class ExpenseRepository:
    def __init__(self, path):
        self.path = path
        self._run("CREATE TABLE IF NOT EXISTS expenses(id INTEGER PRIMARY KEY, title TEXT NOT NULL,"
                  " category TEXT NOT NULL, amount REAL NOT NULL CHECK(amount>0), currency TEXT NOT NULL,"
                  " amount_kzt REAL NOT NULL, spent_on TEXT NOT NULL)")
    def _run(self, sql, args=()):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.row_factory = sqlite3.Row
            cur = db.execute(sql, args)
            return [dict(r) for r in cur.fetchall()], cur.lastrowid, cur.rowcount
    def add(self, item):
        sql = f"INSERT INTO expenses({','.join(item)}) VALUES({','.join('?'*len(item))})"
        return {"id": self._run(sql, tuple(item.values()))[1], **item}
    def all(self):
        return self._run("SELECT * FROM expenses ORDER BY spent_on, id")[0]
    def delete(self, i):
        return self._run("DELETE FROM expenses WHERE id=?", (i,))[2] > 0
    def totals(self):
        return self._run("SELECT category, ROUND(SUM(amount_kzt),2) total_kzt FROM expenses GROUP BY category")[0]
