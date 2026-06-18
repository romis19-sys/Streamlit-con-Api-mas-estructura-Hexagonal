import requests
import numpy as np
from datetime import datetime, timedelta
from typing import List, Tuple, Optional
from Dominio.entidades import ResumenEnfermedad, RegistroHistorico, DatosDemograficos
from Dominio.puertos import ServicioEnfermedades
from Dominio.excepciones import ApiCaidaError

class DiseaseAdapter(ServicioEnfermedades):
    _ENFERMEDADES = ["COVID-19", "Dengue", "Malaria", "Zika", "Chikungunya"]
    _CONSEJOS = {
        "COVID-19": "Lavate las manos frecuentemente, usa mascarilla en espacios cerrados y mantene el esquema de vacunacion al dia.",
        "Dengue": "Elimina criaderos de mosquitos en recipientes con agua, usa repelente y mosquiteros en zonas de alto riesgo.",
        "Malaria": "Usa ropa de manga larga, repelente y dormi bajo mosquiteros impregnados con insecticida.",
        "Zika": "Evita la picadura del mosquito Aedes aegypti y utiliza proteccion en relaciones sexuales si sospechas de infeccion.",
        "Chikungunya": "Elimina aguas estancadas cerca de tu hogar y aplica larvicidas en depositos de agua no potabilizada."
    }

    def obtener_lista_enfermedades(self) -> List[str]:
        return self._ENFERMEDADES.copy()

    def obtener_datos(self, enfermedad: str) -> Tuple[Optional[ResumenEnfermedad], List[RegistroHistorico]]:
        if enfermedad == "COVID-19":
            return self._obtener_covid_real()
        return self._generar_datos_simulados(enfermedad)

    def _obtener_covid_real(self) -> Tuple[Optional[ResumenEnfermedad], List[RegistroHistorico]]:
        resumen = None
        historial = []
        try:
            res_resumen = requests.get("https://disease.sh/v3/covid-19/countries/nicaragua", timeout=10)
            if res_resumen.status_code == 200:
                data = res_resumen.json()
                resumen = ResumenEnfermedad(
                    enfermedad="COVID-19",
                    casos=data["cases"],
                    recuperados=data["recovered"],
                    fallecidos=data["deaths"],
                    activos=data["active"]
                )
            res_hist = requests.get("https://disease.sh/v3/covid-19/historical/nicaragua?lastdays=all", timeout=10)
            if res_hist.status_code == 200:
                tl = res_hist.json()["timeline"]
                fechas = list(tl["cases"].keys())
                for f in fechas:
                    historial.append(RegistroHistorico(
                        fecha=f,
                        casos=tl["cases"][f],
                        recuperados=tl["recovered"][f],
                        fallecidos=tl["deaths"][f]
                    ))
            if resumen is None and not historial:
                raise ApiCaidaError("No se pudieron obtener datos de COVID-19")
        except requests.RequestException as e:
            raise ApiCaidaError(f"Error de conexion con API: {e}")
        return resumen, historial

    def _generar_datos_simulados(self, enfermedad: str) -> Tuple[Optional[ResumenEnfermedad], List[RegistroHistorico]]:
        semilla = sum(ord(c) for c in enfermedad)
        np.random.seed(semilla)
        fechas = [datetime.now() - timedelta(days=x) for x in range(365, 0, -1)]
        x = np.linspace(0, 10, 365)
        estacional = np.sin(x) * 50 + 100
        ruido = np.random.normal(0, 10, 365)
        base = {"Dengue": 2000, "Malaria": 1500, "Zika": 500, "Chikungunya": 800}
        valor_inicio = base.get(enfermedad, 1000)
        tendencia_casos = np.cumsum(np.abs(ruido) + 2) + valor_inicio
        tendencia_recuperados = tendencia_casos * 0.92 + np.random.normal(0, 5, 365)
        tendencia_fallecidos = tendencia_casos * 0.005 + np.random.normal(0, 1, 365)
        historial = []
        for i in range(365):
            historial.append(RegistroHistorico(
                fecha=fechas[i].strftime("%Y-%m-%d"),
                casos=int(tendencia_casos[i] + estacional[i]),
                recuperados=int(tendencia_recuperados[i] + estacional[i] * 0.8),
                fallecidos=int(tendencia_fallecidos[i])
            ))
        if not historial:
            return None, []
        ultimo = historial[-1]
        resumen = ResumenEnfermedad(
            enfermedad=enfermedad,
            casos=ultimo.casos,
            recuperados=ultimo.recuperados,
            fallecidos=ultimo.fallecidos,
            activos=max(ultimo.casos - ultimo.recuperados - ultimo.fallecidos, 0)
        )
        return resumen, historial

    def obtener_estadisticas_demograficas(self, enfermedad: str, casos_totales: int) -> DatosDemograficos:
        semilla = sum(ord(c) for c in enfermedad)
        np.random.seed(semilla)
        prop_f = (50 + np.random.randint(-5, 10)) / 100
        casos_f = int(casos_totales * prop_f)
        casos_m = casos_totales - casos_f
        genero = [
            {"Sexo": "Femenino", "Casos": casos_f},
            {"Sexo": "Masculino", "Casos": casos_m}
        ]
        proporciones_edad = [0.45, 0.30, 0.15, 0.10] if enfermedad == "Dengue" else [0.15, 0.45, 0.30, 0.10]
        casos_edad = [int(casos_totales * r) for r in proporciones_edad]
        casos_edad[-1] = casos_totales - sum(casos_edad[:-1])
        edad = [
            {"Rango": "0-18", "Reportes": casos_edad[0]},
            {"Rango": "19-40", "Reportes": casos_edad[1]},
            {"Rango": "41-60", "Reportes": casos_edad[2]},
            {"Rango": "60+", "Reportes": casos_edad[3]}
        ]
        deptos = ["Managua", "Leon", "Matagalpa", "Esteli", "Chinandega", "Masaya", "Granada", "Jinotega", "Rivas", "Carazo"]
        otros = deptos[1:]
        np.random.shuffle(otros)
        todos = ["Managua"] + otros
        pesos = sorted([np.random.rand() for _ in range(10)], reverse=True)
        casos_depto = [int(casos_totales * (p / sum(pesos))) for p in pesos]
        casos_depto[0] += casos_totales - sum(casos_depto)
        departamento = [{"Departamento": d, "Casos": c} for d, c in zip(todos, casos_depto)]
        return DatosDemograficos(genero=genero, edad=edad, departamento=departamento)

    def obtener_consejos_prevencion(self, enfermedad: str) -> str:
        return self._CONSEJOS.get(enfermedad, "Mantene habitos de higiene saludables.")
