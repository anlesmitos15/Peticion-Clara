"""Datos sintéticos deterministas, sin información institucional."""
from datetime import date, timedelta

def rows(n=24, today=None):
    today = today or date.today()
    categories = ["Petición", "Queja", "Reclamo", "Sugerencia", "Denuncia"]
    for i in range(n):
        yield (f"ACA-{i+1:05}", categories[i % 5], f"Solicitud ficticia {i+1}",
               f"Equipo {i%4+1}", (today-timedelta(days=20)).isoformat(),
               (today+timedelta(days=i%21-7)).isoformat(),
               "Respondida" if i%5==0 else "En trámite")
