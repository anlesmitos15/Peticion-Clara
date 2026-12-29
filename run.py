"""Arranque local, sin secretos almacenados en el repositorio."""
import argparse
import getpass
import os
import secrets
from waitress import serve
from werkzeug.security import generate_password_hash

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", choices=["initial","refined"], default="refined")
    parser.add_argument("--port", type=int)
    args = parser.parse_args()
    if args.version == "initial":
        from baseline.app import create_app
        app = create_app()
        port = args.port or 5001
    else:
        from refined.app import create_app
        if not os.getenv("PASSWORD_HASH"):
            password = getpass.getpass("Crea una contraseña local (mínimo 12 caracteres): ")
            if len(password) < 12:
                raise SystemExit("Contraseña demasiado corta.")
            os.environ["PASSWORD_HASH"] = generate_password_hash(password)
        os.environ.setdefault("SECRET_KEY", secrets.token_hex(32))
        app = create_app()
        port = args.port or 5000
    print(f"Abre http://127.0.0.1:{port} (Ctrl+C para detener)", flush=True)
    serve(app, host="127.0.0.1", port=port)

if __name__ == "__main__":
    main()
