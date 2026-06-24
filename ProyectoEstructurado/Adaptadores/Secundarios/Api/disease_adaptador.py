import numpy as np
from typing import List, Tuple, Optional, Dict
from Dominio.entidades import ResumenEnfermedad, RegistroHistorico, DatosDemograficos
from Dominio.puertos import ServicioEnfermedades, ProveedorDatosSimulados
from .proveedores import CovidProveedor, DengueProveedor, MalariaProveedor, ZikaProveedor, ChikungunyaProveedor


class DiseaseAdapter(ServicioEnfermedades):
    _CONSEJOS = {
        "COVID-19": "Lavate las manos frecuentemente, usa mascarilla en espacios cerrados y mantene el esquema de vacunacion al dia.",
        "Dengue": "Elimina criaderos de mosquitos en recipientes con agua, usa repelente y mosquiteros en zonas de alto riesgo.",
        "Malaria": "Usa ropa de manga larga, repelente y dormi bajo mosquiteros impregnados con insecticida.",
        "Zika": "Evita la picadura del mosquito Aedes aegypti y utiliza proteccion en relaciones sexuales si sospechas de infeccion.",
        "Chikungunya": "Elimina aguas estancadas cerca de tu hogar y aplica larvicidas en depositos de agua no potabilizada.",
    }

    def __init__(self):
        self._proveedores: Dict[str, ProveedorDatosSimulados] = {}
        self._registrar_proveedores()

    def _registrar_proveedores(self):
        self._proveedores["COVID-19"] = CovidProveedor()
        self._proveedores["Dengue"] = DengueProveedor()
        self._proveedores["Malaria"] = MalariaProveedor()
        self._proveedores["Zika"] = ZikaProveedor()
        self._proveedores["Chikungunya"] = ChikungunyaProveedor()

    def obtener_lista_enfermedades(self) -> List[str]:
        return list(self._proveedores.keys())

    def obtener_datos(self, enfermedad: str) -> Tuple[Optional[ResumenEnfermedad], List[RegistroHistorico]]:
        proveedor = self._proveedores.get(enfermedad)
        if proveedor is None:
            return None, []
        return proveedor.generar(enfermedad)

    def obtener_estadisticas_demograficas(self, enfermedad: str, casos_totales: int) -> DatosDemograficos:
        semilla = sum(ord(c) for c in enfermedad)
        np.random.seed(semilla)
        prop_f = (50 + np.random.randint(-5, 10)) / 100
        casos_f = int(casos_totales * prop_f)
        casos_m = casos_totales - casos_f
        genero = [
            {"Sexo": "Femenino", "Casos": casos_f},
            {"Sexo": "Masculino", "Casos": casos_m},
        ]
        proporciones_edad = [0.45, 0.30, 0.15, 0.10] if enfermedad == "Dengue" else [0.15, 0.45, 0.30, 0.10]
        casos_edad = [int(casos_totales * r) for r in proporciones_edad]
        casos_edad[-1] = casos_totales - sum(casos_edad[:-1])
        edad = [
            {"Rango": "0-18", "Reportes": casos_edad[0]},
            {"Rango": "19-40", "Reportes": casos_edad[1]},
            {"Rango": "41-60", "Reportes": casos_edad[2]},
            {"Rango": "60+", "Reportes": casos_edad[3]},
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
