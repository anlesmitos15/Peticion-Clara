"""Guardar respuestas HTML reales (sin token CSRF) para revisión offline."""
import re
import tempfile
import secrets
from pathlib import Path
from werkzeug.security import generate_password_hash
from baseline.app import create_app as initial
from refined.app import create_app as refined

with tempfile.TemporaryDirectory() as tmp:
    out=Path("evidence")
    out.mkdir(exist_ok=True)
    base=initial(Path(tmp)/"initial.sqlite").test_client()
    (out/"initial_response.html").write_bytes(base.get("/").data)
    password=secrets.token_hex(16)
    client=refined(dict(DATABASE=str(Path(tmp)/"refined.sqlite"),SECRET_KEY=secrets.token_hex(32),
        PASSWORD_HASH=generate_password_hash(password))).test_client()
    client.get("/login")
    with client.session_transaction() as session:
        csrf=session["csrf"]
    client.post("/login",data={"csrf":csrf,"password":password})
    html=client.get("/").data.decode()
    html=re.sub(r'(name="csrf" value=")[^"]+','\\1OMITIDO',html)
    html=html.replace('href="/static/style.css"','href="../refined/static/style.css"')
    (out/"refined_response.html").write_text(html,encoding="utf-8")
    print("GET /health:",client.get("/health").status_code,client.get("/health").json)
    print("Respuestas HTML guardadas. Son instantáneas, no capturas de navegador ni aplicaciones autónomas.")
