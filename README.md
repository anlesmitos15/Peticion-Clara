# Petición Clara — ACA CUN
Proyecto académico original de PQRSD con datos ficticios. No es un sistema institucional ni calcula términos legales: el vencimiento se captura manualmente y el semáforo usa días calendario. La versión inicial, deliberadamente simple, solo se debe ejecutar en localhost.

## Windows: primera ejecución
1. Instalar Python 3.12 de python.org (activar Add Python to PATH), Git de git-scm.com y opcional VS Code. Instalar Docker Desktop solamente para la fase Docker (WSL2).
2. Extraer el ZIP, entrar en carpeta proyecto, abrir PowerShell en la carpeta que contiene run.py.
3. Ejecutar línea por línea:
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe run.py --version initial
```
4. Abrir http://127.0.0.1:5001, tomar captura. Ctrl+C para parar. Ejecutar:
```powershell
.\.venv\Scripts\python.exe run.py --version refined
```
Escribir una contraseña propia de 12+ caracteres (no se verá en pantalla). Abrir http://127.0.0.1:5000, ingresar esa misma contraseña. El secreto de sesión se genera cada inicio; la base persiste. Probar buscar, nueva solicitud, editar estado y eliminar un dato de prueba. Capturar pantalla y /health. Para probar vencimiento usar fechas elegidas en relación con hoy.
5. Abrir otra PowerShell en la misma carpeta (o detener app con Ctrl+C). Ejecutar:
```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_initial.py --cov=baseline --cov-report=term --cov-report=html:evidence/coverage_initial --cov-report=json:evidence/coverage_initial.json
.\.venv\Scripts\python.exe -m pytest tests/test_refined.py --cov=refined --cov-report=term --cov-report=html:evidence/coverage_refined --cov-report=json:evidence/coverage_refined.json
.\.venv\Scripts\python.exe -m ruff check baseline
.\.venv\Scripts\python.exe -m ruff check refined tests tools run.py seed.py
.\.venv\Scripts\python.exe -m bandit -r baseline -f json -o evidence/bandit_initial.json
.\.venv\Scripts\python.exe -m bandit -r refined -f json -o evidence/bandit_refined.json
.\.venv\Scripts\python.exe -m pip_audit -r baseline/requirements.txt --no-deps -f json -o evidence/audit_initial.json
.\.venv\Scripts\python.exe -m pip_audit -r refined/requirements.txt --no-deps -f json -o evidence/audit_refined.json
.\.venv\Scripts\python.exe -m tools.measure
```
El linter inicial debe mostrar 1 importación sin uso. La auditoría podría detectar hallazgos nuevos o fallar si no hay red; conservar el resultado y no afirmar cero vulnerabilidades. Abrir los index.html de coverage con doble clic. La carga ejecuta 300 consultas HTTP por versión, 8 clientes y 5.000 registros sintéticos nuevos; no reutiliza tu base.
## Docker
Con Docker Desktop iniciado:
```powershell
.\.venv\Scripts\python.exe -m tools.envfile
docker build -t peticion-clara:v1 .
docker volume create aca-data
docker run -d --name aca -p 127.0.0.1:8000:8000 --env-file .env -v aca-data:/app/data peticion-clara:v1
docker ps
curl.exe http://127.0.0.1:8000/health
docker logs --tail 20 aca
```
Abrir http://127.0.0.1:8000, usar contraseña elegida para Docker. Detener: docker stop aca. Reiniciar: docker start aca. No subir .env; no exponer puertos a internet.
## GitHub
El ZIP contiene proyecto y un bundle de historial local. Desde carpeta que contiene proyecto.bundle, ejecutar git clone proyecto.bundle aca-pqrsd, entrar a aca-pqrsd. El historial tiene baseline y refinamiento. Crear repositorio vacío en GitHub (sin README), público o con acceso al docente. En el clon:
```powershell
git remote remove origin
git remote add origin https://github.com/TU-USUARIO/TU-REPO.git
git push -u origin main
git push origin --tags
```
Abrir pestaña Actions, workflow Calidad y empaquetado. Capturar ejecución real (verde solo si todos los pasos pasan). Si falla, abrir paso y corregir; no ignorar auditoría. Agregar URL al informe. Para revisión: crear rama (git switch -c docs/revision), cambiar README, commit, push, abrir PR hacia main; revisar cambios y fusionar. Si es individual, documentar autorrevisión real; no inventar revisor.
## Evidencias
Capturas reales incluidas si pudieron ejecutarse. Repetir en Windows: 01 inicial, 02 ingreso, 03 tablero, 04 registro, 05 prueba edición, 06 health, 07 pytest, 08 cobertura, 09 linter, 10 auditoría, 11 carga, 12 docker ps/health, 13 GitHub Actions y commits. No mostrar contraseña o .env. Guardar captura con fecha y comando visible. Reportar métricas reales de tu entorno y anexar reportes. El resultado local no equivale a producción.
