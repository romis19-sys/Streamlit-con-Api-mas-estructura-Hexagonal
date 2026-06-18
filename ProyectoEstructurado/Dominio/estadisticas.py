import statistics
from typing import List
from .entidades import RegistroHistorico

def calcular_estadisticas(historial: List[RegistroHistorico]) -> dict:
    if not historial:
        return {}

    casos = [r.casos for r in historial]
    recuperados = [r.recuperados for r in historial]
    fallecidos = [r.fallecidos for r in historial]

    media_casos = statistics.mean(casos)
    mediana_casos = statistics.median(casos)

    try:
        desviacion = statistics.stdev(casos)
    except statistics.StatisticsError:
        desviacion = 0.0

    total_casos = casos[-1] if casos else 0
    total_recuperados = recuperados[-1] if recuperados else 0
    total_fallecidos = fallecidos[-1] if fallecidos else 0

    letalidad = (total_fallecidos / total_casos * 100) if total_casos > 0 else 0.0
    tasa_recuperacion = (total_recuperados / total_casos * 100) if total_casos > 0 else 0.0
    tasa_mortalidad = (total_fallecidos / total_casos * 100) if total_casos > 0 else 0.0

    mitad = len(casos) // 2
    primera_mitad = sum(casos[:mitad]) / mitad if mitad > 0 else 0
    segunda_mitad = sum(casos[mitad:]) / (len(casos) - mitad) if (len(casos) - mitad) > 0 else 0

    if segunda_mitad > primera_mitad * 1.1:
        tendencia = "En aumento"
    elif segunda_mitad < primera_mitad * 0.9:
        tendencia = "En descenso"
    else:
        tendencia = "Estable"

    return {
        "media_casos": round(media_casos, 2),
        "mediana_casos": mediana_casos,
        "desviacion_estandar": round(desviacion, 2),
        "total_casos": total_casos,
        "total_recuperados": total_recuperados,
        "total_fallecidos": total_fallecidos,
        "letalidad": round(letalidad, 2),
        "tasa_recuperacion": round(tasa_recuperacion, 2),
        "tasa_mortalidad": round(tasa_mortalidad, 2),
        "tendencia": tendencia,
    }
