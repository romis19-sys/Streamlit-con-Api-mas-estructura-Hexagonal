from dataclasses import dataclass
from typing import List, Optional, Tuple

KPI_TUPLE = Tuple[str, str, Tuple[int, int, int]]

@dataclass
class KPI:
    nombre: str
    valor: str
    color: Tuple[int, int, int]

@dataclass
class Enfermedad:
    nombre: str
    descripcion: str = ""

@dataclass
class ResumenEnfermedad:
    enfermedad: str
    casos: int
    recuperados: int
    fallecidos: int
    activos: int

@dataclass
class RegistroHistorico:
    fecha: str
    casos: int
    recuperados: int
    fallecidos: int

@dataclass
class DatosDemograficos:
    genero: List
    edad: List
    departamento: List

@dataclass
class ResultadoConsulta:
    enfermedad: str
    resumen: ResumenEnfermedad
    historial: List[RegistroHistorico]
    demograficos: DatosDemograficos
    consejo_prevencion: str
    recomendacion_ia: str
    modo_offline: bool
    estadisticas: Optional[dict] = None

@dataclass
class Campania:
    nombre: str
    departamento: str
    enfermedad: str
    poblacion_objetivo: int
    estado: str = "Activa"

@dataclass
class ConsultaHistorial:
    fecha: str
    enfermedad: str
    casos: int
    estado: str
