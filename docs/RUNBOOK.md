# Runbook operativo
Alcance: ambiente de laboratorio, un operador, datos ficticios. No divulgar .env ni capturar sus valores.
1. Caída: consultar http://127.0.0.1:8000/health (Docker) o :5000/health (local). Si no responde, verificar proceso y puerto; Docker: docker ps -a y docker logs --tail 100 aca. Reiniciar con docker start aca; volver a verificar health y login.
2. HTTP 5xx: revisar logs por ruta, estado y hora; verificar acceso a SQLite, disco y permisos; no eliminar la base. Si persiste, detener escrituras y respaldar. Registrar hora, impacto, hallazgo y recuperación.
3. Saturación: ejecutar measure.py fuera del ambiente activo, revisar RPS, p95, errores y carga de CPU. Reducir concurrencia; si persiste, evaluar PostgreSQL y entorno multiusuario.
4. Despliegue fallido: conservar imagen previa etiquetada peticion-clara:v1. Antes de actualizar, detener contenedor y respaldar volumen (o usar sqlite3 backup desde Python); no cambiar esquema sin plan de migración. Si el nuevo health falla, docker rm -f aca y repetir docker run con etiqueta v1 y mismo volumen después de verificar compatibilidad. No restaurar a ciegas; preservar datos nuevos.
5. Backup local: cerrar app; copiar data/refined.sqlite a carpeta privada; conservar fecha. Verificar restauración en otra carpeta con DATABASE apuntando a copia.
6. Seguridad: si se exponen credenciales, detener acceso, generar nuevo .env, invalidar sesiones al rotar SECRET_KEY, revisar historial Git y notificar. Antes de internet: TLS, MFA/roles, rate limiting, auditoría actualizada, copias y restauración probadas.
