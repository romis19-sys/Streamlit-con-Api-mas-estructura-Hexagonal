from .entidades import ResumenEnfermedad
from .puertos import ServicioRecomendaciones


class GeneradorRecomendacionesLocal(ServicioRecomendaciones):
    def generar(self, enfermedad: str, resumen: ResumenEnfermedad) -> str:
        if resumen.activos > 10000:
            return (
                f"ALERTA: {enfermedad} tiene {resumen.activos} casos activos. "
                "Se recomienda intensificar campañas de prevencion y realizar "
                "jornadas de fumigacion o vacunacion masiva."
            )
        if resumen.fallecidos > 0 and (resumen.fallecidos / resumen.casos * 100) > 5:
            return (
                f"ATENCION: La tasa de letalidad de {enfermedad} es elevada. "
                "Fortalecer la atencion hospitalaria y el seguimiento de casos."
            )
        return (
            f"{enfermedad} se mantiene bajo control. "
            "Continuar con las medidas de prevencion establecidas."
        )
