import requests
import numpy as np
from datetime import datetime, timedelta
from typing import List, Tuple, Optional
from Dominio.entidades import ResumenEnfermedad, RegistroHistorico, DatosDemograficos
from Dominio.puertos import ProveedorDatosSimulados
from Dominio.excepciones import ApiCaidaError


class CovidProveedor(ProveedorDatosSimulados):
    def generar(self, enfermedad: str) -> Tuple[Optional[ResumenEnfermedad], List[RegistroHistorico]]:
        resumen = None
        historial = []
        try:
            res_resumen = requests.get(
                "https://disease.sh/v3/covid-19/countries/nicaragua", timeout=10
            )
            if res_resumen.status_code == 200:
                data = res_resumen.json()
                resumen = ResumenEnfermedad(
                    enfermedad="COVID-19",
                    casos=data["cases"],
                    recuperados=data["recovered"],
                    fallecidos=data["deaths"],
                    activos=data["active"],
                )
            res_hist = requests.get(
                "https://disease.sh/v3/covid-19/historical/nicaragua?lastdays=all",
                timeout=10,
            )
            if res_hist.status_code == 200:
                tl = res_hist.json()["timeline"]
                for f in list(tl["cases"].keys()):
                    historial.append(RegistroHistorico(
                        fecha=f,
                        casos=tl["cases"][f],
                        recuperados=tl["recovered"][f],
                        fallecidos=tl["deaths"][f],
                    ))
            if resumen is None and not historial:
                raise ApiCaidaError("No se pudieron obtener datos de COVID-19")
        except requests.RequestException as e:
            raise ApiCaidaError(f"Error de conexion con API: {e}")
        return resumen, historial


class _SimulacionBaseProveedor(ProveedorDatosSimulados):
    def __init__(self, valor_base: int):
        self._valor_base = valor_base

    def generar(self, enfermedad: str) -> Tuple[Optional[ResumenEnfermedad], List[RegistroHistorico]]:
        semilla = sum(ord(c) for c in enfermedad)
        np.random.seed(semilla)
        fechas = [datetime.now() - timedelta(days=x) for x in range(365, 0, -1)]
        x = np.linspace(0, 10, 365)
        estacional = np.sin(x) * 50 + 100
        ruido = np.random.normal(0, 10, 365)
        tendencia_casos = np.cumsum(np.abs(ruido) + 2) + self._valor_base
        tendencia_recuperados = tendencia_casos * 0.92 + np.random.normal(0, 5, 365)
        tendencia_fallecidos = tendencia_casos * 0.005 + np.random.normal(0, 1, 365)
        historial = []
        for i in range(365):
            historial.append(RegistroHistorico(
                fecha=fechas[i].strftime("%Y-%m-%d"),
                casos=int(tendencia_casos[i] + estacional[i]),
                recuperados=int(tendencia_recuperados[i] + estacional[i] * 0.8),
                fallecidos=int(tendencia_fallecidos[i]),
            ))
        if not historial:
            return None, []
        ultimo = historial[-1]
        resumen = ResumenEnfermedad(
            enfermedad=enfermedad,
            casos=ultimo.casos,
            recuperados=ultimo.recuperados,
            fallecidos=ultimo.fallecidos,
            activos=max(ultimo.casos - ultimo.recuperados - ultimo.fallecidos, 0),
        )
        return resumen, historial


class DengueProveedor(_SimulacionBaseProveedor):
    def __init__(self):
        super().__init__(valor_base=2000)


class MalariaProveedor(_SimulacionBaseProveedor):
    def __init__(self):
        super().__init__(valor_base=1500)


class ZikaProveedor(_SimulacionBaseProveedor):
    def __init__(self):
        super().__init__(valor_base=500)


class ChikungunyaProveedor(_SimulacionBaseProveedor):
    def __init__(self):
        super().__init__(valor_base=800)
