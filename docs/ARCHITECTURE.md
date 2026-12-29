# C4 nivel 2 (contenedores)
```mermaid
flowchart LR
    U[Operador académico] -->|HTTP local: formularios y cookie| W[Waitress WSGI]
    W --> A[Flask: rutas, autenticación, CSRF]
    A --> D[Dominio: validaciones y semáforo]
    A --> R[Repositorio: SQL parametrizado]
    R --> DB[(SQLite: radicados)]
    A --> L[Registro JSON y /health]
    C[GitHub Actions] -->|lint, QA, auditoría, build| I[Imagen Docker]
    I --> W
```
La línea base concentra rutas y persistencia en baseline/app.py. La interfaz final conserva las operaciones CRUD; la autenticación agrega una barrera antes de la lógica de negocio. SQLite es local y persistente en un volumen Docker.
