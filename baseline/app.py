"""MVP de laboratorio: NO exponer en red. No usar datos reales."""
import sqlite3
from pathlib import Path
from flask import Flask, request, jsonify, redirect, render_template_string
from seed import rows
import math

def create_app(database="baseline.sqlite", n=24):
    app = Flask(__name__)
    database = str(Path(database))
    with sqlite3.connect(database) as db:
        db.execute("CREATE TABLE IF NOT EXISTS petitions(id INTEGER PRIMARY KEY, radicado TEXT, tipo TEXT, asunto TEXT, responsable TEXT, recibido TEXT, vence TEXT, estado TEXT)")
        if not db.execute("SELECT count(*) FROM petitions").fetchone()[0]:
            db.executemany("INSERT INTO petitions(radicado,tipo,asunto,responsable,recibido,vence,estado) VALUES (?,?,?,?,?,?,?)", rows(n))

    def all_rows(q=""):
        with sqlite3.connect(database) as db:
            db.row_factory = sqlite3.Row
            data = [dict(r) for r in db.execute("SELECT * FROM petitions ORDER BY id DESC")]
        return [r for r in data if q.lower() in r["radicado"].lower()]

    @app.get("/api/peticiones")
    def api():
        return jsonify(all_rows(request.args.get("q", ""))[:25])

    @app.route("/", methods=["GET","POST"])
    def home():
        if request.method == "POST":
            values = [request.form.get(k,"") for k in ("radicado","tipo","asunto","responsable","recibido","vence","estado")]
            with sqlite3.connect(database) as db:
                db.execute("INSERT INTO petitions(radicado,tipo,asunto,responsable,recibido,vence,estado) VALUES (?,?,?,?,?,?,?)", values)
            return redirect("/")
        return render_template_string("""<!doctype html><html lang="es"><meta charset="utf-8"><title>MVP inicial</title>
        <h1>Seguimiento de PQRSD - versión inicial</h1><p>Laboratorio local; datos ficticios.</p>
        <form><input name="q" placeholder="Buscar radicado"><button>Buscar</button></form>
        <h2>Registrar</h2><form method="post">
        {% for k in fields %}<label>{{k}} <input name="{{k}}" placeholder="{{k}}"></label><br>{% endfor %}
        <button>Guardar</button></form>
        <h2>Solicitudes</h2><table border="1"><tr>{% for k in fields %}<th>{{k}}</th>{% endfor %}<th>Acciones</th></tr>
        {% for r in data %}<tr>{% for k in fields %}<td>{{r[k]}}</td>{% endfor %}
        <td><form action="/editar/{{r.id}}" method="post"><input name="estado" placeholder="Estado"><button>Actualizar</button></form>
        <form action="/eliminar/{{r.id}}" method="post"><button>Eliminar</button></form></td></tr>{% endfor %}</table></html>""",
        fields=("radicado","tipo","asunto","responsable","recibido","vence","estado"),data=all_rows(request.args.get("q","")))

    @app.post("/editar/<int:id>")
    def edit(id):
        with sqlite3.connect(database) as db:
            db.execute("UPDATE petitions SET estado=? WHERE id=?", (request.form.get("estado",""),id))
        return redirect("/")

    @app.post("/eliminar/<int:id>")
    def delete(id):
        with sqlite3.connect(database) as db:
            db.execute("DELETE FROM petitions WHERE id=?", (id,))
        return redirect("/")
    return app

if __name__ == "__main__":
    create_app().run(port=5001)
