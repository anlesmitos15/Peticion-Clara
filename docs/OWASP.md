# Revisión OWASP Top 10 (2021), laboratorio
Evaluación cualitativa, no certificación ni pentest. Bandit solo analiza patrones de Python; pip-audit revisa CVE de dependencias; no son equivalentes. Consultar los archivos de evidence.
| Categoría | Inicial | Refinada / limitación |
|---|---|---|
| A01 Control de acceso | Sin login; CRUD abierto | Sesión obligatoria para CRUD y API; token CSRF; un solo perfil, no RBAC |
| A02 Fallos criptográficos | Sin autenticación | Hash scrypt de Werkzeug; cookie HttpOnly/SameSite; TLS pendiente fuera de loopback |
| A03 Inyección | SQL parametrizado y Jinja autoescape | Se conserva parametrización; prueba de SQL y XSS; CSP restrictiva |
| A04 Diseño inseguro | No valida fechas, tipos ni duplicados | Reglas de dominio, restricción UNIQUE, límites |
| A05 Configuración | No cabeceras ni límite de cuerpo | CSP, nosniff, DENY, límite de 16 KiB; CORS no habilitado |
| A06 Componentes vulnerables | Versiones fijadas | Misma lista de dependencias (no atribuir mejora); ejecutar pip-audit en ambas; escaneo imagen pendiente |
| A07 Identidad | No login | Hash fuera del repositorio, sesión 2 h; limitación de intentos/MFA pendientes |
| A08 Integridad | Sin CI | Pipeline explícito y dependencias fijadas; firmas y SBOM pendientes |
| A09 Logging | Sin registro estructurado | JSON de ruta, estado y latencia, sin cuerpo; alertas/retención pendientes |
| A10 SSRF | No realiza peticiones externas a partir de entrada | Sin funcionalidad SSRF; revisar si se agregan integraciones |
