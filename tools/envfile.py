"""Crea un archivo local para Docker. No subirlo a Git."""
import getpass
import secrets
from pathlib import Path
from werkzeug.security import generate_password_hash

p = Path(".env")
if p.exists():
    raise SystemExit(".env ya existe. No sobrescrito.")
password = getpass.getpass("Contraseña local (12 caracteres o más): ")
if len(password) < 12:
    raise SystemExit("Contraseña demasiado corta.")
p.write_text(f"SECRET_KEY={secrets.token_hex(32)}\nPASSWORD_HASH={generate_password_hash(password)}\nCOOKIE_SECURE=0\nDATABASE=/app/data/refined.sqlite\n",encoding="utf-8")
print(".env creado; excluido por .gitignore.")
