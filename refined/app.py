"""Aplicación Flask; configuración inyectable para pruebas y despliegue."""
import hmac
import json
import os
import secrets
import sqlite3
import time
from datetime import date, timedelta, datetime, timezone
from functools import wraps
from pathlib import Path
from flask import Flask, abort, flash, g, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash
from . import repository as repo
from .domain import TYPES, STATES, validate, semaphore

def create_app(config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.getenv("SECRET_KEY"), PASSWORD_HASH=os.getenv("PASSWORD_HASH"),
        DATABASE=os.getenv("DATABASE", "data/refined.sqlite"),
        SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE") == "1",
        MAX_CONTENT_LENGTH=16384, PERMANENT_SESSION_LIFETIME=timedelta(hours=2), SEED_COUNT=24)
    app.config.update(config or {})
    if not app.config["SECRET_KEY"] or not app.config["PASSWORD_HASH"]:
        raise RuntimeError("Configura SECRET_KEY y PASSWORD_HASH antes de iniciar.")
    database = app.config["DATABASE"]
    Path(database).parent.mkdir(parents=True, exist_ok=True)
    repo.init(database, app.config["SEED_COUNT"])

    def csrf():
        if "csrf" not in session:
            session["csrf"] = secrets.token_urlsafe(32)
        return session["csrf"]
    app.jinja_env.globals["csrf"] = csrf

    @app.before_request
    def protect():
        g.started = time.perf_counter()
        if request.method == "POST":
            expected = session.get("csrf", "")
            supplied = request.form.get("csrf", "")
            if not expected or not hmac.compare_digest(expected, supplied):
                abort(400)

    @app.after_request
    def headers(response):
        response.headers.update({"X-Content-Type-Options":"nosniff",
          "X-Frame-Options":"DENY", "Referrer-Policy":"no-referrer",
          "Content-Security-Policy":"default-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'",
          "Cache-Control":"no-store"})
        if app.config["SESSION_COOKIE_SECURE"]:
            response.headers["Strict-Transport-Security"] = "max-age=31536000"
        app.logger.info(json.dumps({"timestamp":datetime.now(timezone.utc).isoformat(),
             "level":"error" if response.status_code >= 500 else "info",
             "route":request.url_rule.rule if request.url_rule else "unknown",
             "method":request.method,"status":response.status_code,
             "ms":round((time.perf_counter()-g.started)*1000,3)}))
        return response

    def auth(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            if not session.get("authenticated"):
                return redirect(url_for("login"))
            return fn(*args, **kwargs)
        return wrapped

    @app.route("/login", methods=["GET","POST"])
    def login():
        if request.method == "POST":
            if check_password_hash(app.config["PASSWORD_HASH"], request.form.get("password","")):
                session.clear()
                session["authenticated"] = True
                session.permanent = True
                return redirect(url_for("home"))
            flash("Credenciales incorrectas.")
            return render_template("login.html"), 401
        return render_template("login.html")

    @app.post("/logout")
    @auth
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.get("/health")
    def health():
        try:
            repo.count(database)
            return jsonify(status="ok")
        except sqlite3.Error:
            return jsonify(status="unavailable"),503

    @app.get("/")
    @auth
    def home():
        q = request.args.get("q","")[:40]
        page = max(1, min(request.args.get("page",1,type=int),10000))
        today = date.today()
        records = repo.search(database,q,page)
        for record in records:
            record["semaphore"] = semaphore(record["vence"],record["estado"],today)
        return render_template("home.html", records=records, q=q, page=page,
            count=repo.count(database,q), stats=repo.stats(database,today.isoformat(),(today+timedelta(days=3)).isoformat()))

    @app.get("/api/peticiones")
    @auth
    def api():
        return jsonify(repo.search(database,request.args.get("q","")[:40]))

    @app.route("/nueva",methods=["GET","POST"])
    @app.route("/editar/<int:ident>",methods=["GET","POST"])
    @auth
    def form(ident=None):
        data = repo.get(database,ident) if ident is not None else {}
        if data is None:
            abort(404)
        if request.method == "POST":
            data = request.form.to_dict()
            try:
                repo.save(database,validate(data),ident)
                flash("Solicitud guardada.")
                return redirect(url_for("home"))
            except ValueError as exc:
                flash(str(exc))
            except sqlite3.IntegrityError:
                flash("El radicado ya existe.")
            return render_template("form.html",data=data,types=TYPES,states=STATES,ident=ident),400
        return render_template("form.html",data=data,types=TYPES,states=STATES,ident=ident)

    @app.post("/eliminar/<int:ident>")
    @auth
    def delete(ident):
        if not repo.delete(database,ident):
            abort(404)
        flash("Solicitud eliminada.")
        return redirect(url_for("home"))

    @app.errorhandler(400)
    @app.errorhandler(404)
    @app.errorhandler(413)
    @app.errorhandler(500)
    def error(exc):
        return render_template("error.html",code=exc.code),exc.code
    app.logger.setLevel("INFO")
    return app
