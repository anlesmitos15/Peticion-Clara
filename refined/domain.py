"""Reglas de negocio independientes de Flask y SQLite."""
from datetime import date

TYPES = ("Petición", "Queja", "Reclamo", "Sugerencia", "Denuncia")
STATES = ("En trámite", "Respondida")
FIELDS = ("radicado", "tipo", "asunto", "responsable", "recibido", "vence", "estado")

def validate(form):
    data = {k: str(form.get(k, "")).strip() for k in FIELDS}
    for k, limit in (("radicado", 40), ("asunto", 200), ("responsable", 80)):
        if not 1 <= len(data[k]) <= limit:
            raise ValueError(f"Verifica el campo {k} (máximo {limit} caracteres).")
    if data["tipo"] not in TYPES or data["estado"] not in STATES:
        raise ValueError("Tipo o estado inválido.")
    try:
        received = date.fromisoformat(data["recibido"])
        due = date.fromisoformat(data["vence"])
    except ValueError as exc:
        raise ValueError("Ingresa fechas válidas.") from exc
    if due < received:
        raise ValueError("El vencimiento no puede ser anterior a la recepción.")
    return data

def semaphore(due, state, today=None):
    if state == "Respondida":
        return "Respondida"
    remaining = (date.fromisoformat(due) - (today or date.today())).days
    if remaining < 0:
        return "Vencida"
    return "Próxima" if remaining <= 3 else "Vigente"
