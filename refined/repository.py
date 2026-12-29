"""Persistencia SQL parametrizada y transacciones acotadas."""
import sqlite3
from contextlib import contextmanager
from seed import rows
from .domain import FIELDS

@contextmanager
def connection(database):
    db = sqlite3.connect(database, timeout=5)
    db.row_factory = sqlite3.Row
    try:
        with db:
            yield db
    finally:
        db.close()

def init(database, n=24):
    with connection(database) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS petitions(
            id INTEGER PRIMARY KEY, radicado TEXT NOT NULL UNIQUE COLLATE NOCASE,
            tipo TEXT NOT NULL, asunto TEXT NOT NULL, responsable TEXT NOT NULL,
            recibido TEXT NOT NULL, vence TEXT NOT NULL, estado TEXT NOT NULL)""")
        db.execute("CREATE INDEX IF NOT EXISTS idx_estado_vence ON petitions(estado,vence)")
        db.execute("CREATE TABLE IF NOT EXISTS metadata(key TEXT PRIMARY KEY)")
        if not db.execute("SELECT 1 FROM metadata WHERE key='seeded'").fetchone():
            db.executemany("INSERT INTO petitions(radicado,tipo,asunto,responsable,recibido,vence,estado) VALUES (?,?,?,?,?,?,?)", rows(n))
            db.execute("INSERT INTO metadata VALUES ('seeded')")

def search(database, q="", page=1):
    with connection(database) as db:
        return [dict(r) for r in db.execute(
            "SELECT * FROM petitions WHERE instr(lower(radicado),lower(?))>0 ORDER BY id DESC LIMIT 25 OFFSET ?",
            (q, (page-1)*25))]

def count(database, q=""):
    with connection(database) as db:
        return db.execute("SELECT count(*) FROM petitions WHERE instr(lower(radicado),lower(?))>0",(q,)).fetchone()[0]

def stats(database, today, soon):
    with connection(database) as db:
        return dict(db.execute("""SELECT count(*) AS total,
            coalesce(sum(estado='Respondida'),0) AS respondidas,
            coalesce(sum(estado!='Respondida' AND vence<?),0) AS vencidas,
            coalesce(sum(estado!='Respondida' AND vence BETWEEN ? AND ?),0) AS proximas
            FROM petitions""",(today,today,soon)).fetchone())

def get(database, ident):
    with connection(database) as db:
        row = db.execute("SELECT * FROM petitions WHERE id=?", (ident,)).fetchone()
        return dict(row) if row else None

def save(database, data, ident=None):
    values = tuple(data[k] for k in FIELDS)
    with connection(database) as db:
        if ident is None:
            db.execute("INSERT INTO petitions(radicado,tipo,asunto,responsable,recibido,vence,estado) VALUES (?,?,?,?,?,?,?)", values)
        else:
            db.execute("UPDATE petitions SET radicado=?,tipo=?,asunto=?,responsable=?,recibido=?,vence=?,estado=? WHERE id=?", (*values,ident))

def delete(database, ident):
    with connection(database) as db:
        return db.execute("DELETE FROM petitions WHERE id=?", (ident,)).rowcount
