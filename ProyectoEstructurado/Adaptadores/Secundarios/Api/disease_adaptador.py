import numpy as np
from typing import List, Tuple, Optional, Dict
from Dominio.entidades import ResumenEnfermedad, RegistroHistorico, DatosDemograficos
from Dominio.puertos import ServicioEnfermedades, ProveedorDatosSimulados
from Configuracion.ajustes import (
    DEPARTAMENTOS_NICARAGUA, PROPORCIONES_EDAD_POR_ENFERMEDAD,
    PROPORCIONES_EDAD_DEFAULT, RANGOS_EDAD, CONSEJOS_PREVENCION,
)


class DiseaseAdapter(ServicioEnfermedades):
    def __init__(self, proveedores: Dict[str, ProveedorDatosSimulados]):
        self._proveedores = proveedores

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
        proporciones_edad = PROPORCIONES_EDAD_POR_ENFERMEDAD.get(enfermedad, PROPORCIONES_EDAD_DEFAULT)
        casos_edad = [int(casos_totales * r) for r in proporciones_edad]
        casos_edad[-1] = casos_totales - sum(casos_edad[:-1])
        edad = [{"Rango": r, "Reportes": c} for r, c in zip(RANGOS_EDAD, casos_edad)]
        deptos = list(DEPARTAMENTOS_NICARAGUA)
        otros = deptos[1:]
        np.random.shuffle(otros)
        todos = [deptos[0]] + otros[:9]
        pesos = sorted([np.random.rand() for _ in range(len(todos))], reverse=True)
        casos_depto = [int(casos_totales * (p / sum(pesos))) for p in pesos]
        casos_depto[0] += casos_totales - sum(casos_depto)
        departamento = [{"Departamento": d, "Casos": c} for d, c in zip(todos, casos_depto)]
        return DatosDemograficos(genero=genero, edad=edad, departamento=departamento)

    def obtener_consejos_prevencion(self, enfermedad: str) -> str:
        return CONSEJOS_PREVENCION.get(enfermedad, "Mantene habitos de higiene saludables.")
