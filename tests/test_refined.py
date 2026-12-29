from datetime import date
import pytest
from werkzeug.security import generate_password_hash
from refined.app import create_app
from refined.domain import semaphore, validate

DATA = dict(radicado="TEST-001", tipo="Petición", asunto="Ejemplo", responsable="Equipo",
            recibido="2026-12-01", vence="2026-12-15", estado="En trámite")

@pytest.fixture
def client(tmp_path):
    app = create_app(dict(TESTING=True, SECRET_KEY="test-only-not-secret", PASSWORD_HASH=generate_password_hash("test-only-password"),
                          DATABASE=str(tmp_path/"test.sqlite"), SEED_COUNT=4))
    return app.test_client()

def token(client):
    with client.session_transaction() as session:
        return session["csrf"]

def login(client):
    client.get("/login")
    return client.post("/login", data=dict(csrf=token(client),password="test-only-password"))

@pytest.mark.parametrize("due,state,expected", [
    ("2026-12-01","En trámite","Vencida"),("2026-12-10","En trámite","Próxima"),
    ("2026-12-13","En trámite","Próxima"),("2026-12-14","En trámite","Vigente"),
    ("2026-12-01","Respondida","Respondida")])
def test_semaphore(due,state,expected):
    assert semaphore(due,state,date(2026,12,10)) == expected

@pytest.mark.parametrize("change", [{"radicado":""},{"tipo":"x"},{"estado":"x"},{"vence":"bad"},{"vence":"2026-11-01"},{"asunto":"x"*201}])
def test_invalid(change):
    with pytest.raises(ValueError):
        validate({**DATA,**change})

def test_valid():
    assert validate(DATA)==DATA

def test_auth_headers_health(client):
    assert client.get("/").status_code==302
    assert client.get("/api/peticiones").status_code==302
    r=client.get("/health")
    assert r.json=={"status":"ok"}
    assert r.headers["X-Frame-Options"]=="DENY"
    assert "default-src 'self'" in r.headers["Content-Security-Policy"]
    assert "HttpOnly" in client.get("/login").headers["Set-Cookie"]
    assert client.post("/login",data={}).status_code==400
    assert client.post("/login",data={"csrf":token(client),"password":"bad"}).status_code==401
    assert login(client).status_code==302
    assert client.get("/").status_code==200

def test_workflow_crud(client):
    login(client)
    assert client.get("/nueva").status_code==200
    assert client.post("/nueva",data=DATA).status_code==400
    assert client.get("/").status_code==200
    csrf=token(client)
    assert client.post("/nueva",data={**DATA,"csrf":csrf}).status_code==302
    assert client.post("/nueva",data={**DATA,"csrf":csrf}).status_code==400
    row=client.get("/api/peticiones?q=TEST-001").json[0]
    ident=row["id"]
    assert client.get(f"/editar/{ident}").status_code==200
    assert client.post(f"/editar/{ident}",data={**DATA,"estado":"Respondida","csrf":csrf}).status_code==302
    assert client.get("/api/peticiones?q=TEST-001").json[0]["estado"]=="Respondida"
    assert client.get("/api/peticiones?q=%27%20OR%201%3D1").json==[]
    assert client.post(f"/eliminar/{ident}",data={"csrf":csrf}).status_code==302
    assert client.get("/api/peticiones?q=TEST-001").json==[]
    assert client.get(f"/editar/{ident}").status_code==404
    assert client.post(f"/eliminar/{ident}",data={"csrf":csrf}).status_code==404
    assert client.post("/logout",data={"csrf":csrf}).status_code==302
    assert client.get("/").status_code==302

def test_xss_escaped(client):
    login(client)
    client.get("/")
    client.post("/nueva",data={**DATA,"asunto":"<script>test</script>","csrf":token(client)})
    page=client.get("/").data
    assert b"&lt;script&gt;test&lt;/script&gt;" in page
    assert b"<script>test</script>" not in page
