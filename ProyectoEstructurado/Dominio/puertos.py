from abc import ABC, abstractmethod
from typing import List, Tuple, Optional
from .entidades import ResumenEnfermedad, RegistroHistorico, DatosDemograficos, Campania, ConsultaHistorial, ResultadoConsulta

class ServicioEnfermedades(ABC):
    @abstractmethod
    def obtener_lista_enfermedades(self) -> List[str]:
        ...

    @abstractmethod
    def obtener_datos(self, enfermedad: str) -> Tuple[Optional[ResumenEnfermedad], List[RegistroHistorico]]:
        ...

    @abstractmethod
    def obtener_estadisticas_demograficas(self, enfermedad: str, casos_totales: int) -> DatosDemograficos:
        ...

    @abstractmethod
    def obtener_consejos_prevencion(self, enfermedad: str) -> str:
        ...

class ServicioIA(ABC):
    @abstractmethod
    def generar_recomendacion(self, enfermedad: str, resumen: ResumenEnfermedad) -> str:
        ...

    @abstractmethod
    def chat(self, enfermedad: str, mensaje: str, contexto: str) -> str:
        ...

class PuertoEnfermedades(ABC):
    @abstractmethod
    def guardar_datos(self, enfermedad: str, resumen: ResumenEnfermedad, historial: List[RegistroHistorico]) -> None:
        ...

    @abstractmethod
    def cargar_datos(self, enfermedad: str) -> Tuple[Optional[ResumenEnfermedad], List[RegistroHistorico]]:
        ...

class PuertoHistorial(ABC):
    @abstractmethod
    def guardar_consulta(self, consulta: ConsultaHistorial) -> None:
        ...

    @abstractmethod
    def obtener_historial(self, limite: int = 10) -> List[ConsultaHistorial]:
        ...

class PuertoCampanias(ABC):
    @abstractmethod
    def listar_campanas(self) -> List[Campania]:
        ...

    @abstractmethod
    def registrar_campana(self, campania: Campania) -> None:
        ...

    @abstractmethod
    def eliminar_campana(self, nombre: str) -> None:
        ...

class RepositorioSalud(ABC):
    @abstractmethod
    def obtener_lista_enfermedades(self) -> List[str]:
        ...

    @abstractmethod
    def obtener_datos(self, enfermedad: str) -> Tuple[Optional[ResumenEnfermedad], List[RegistroHistorico]]:
        ...

    @abstractmethod
    def obtener_estadisticas_demograficas(self, enfermedad: str, casos_totales: int) -> DatosDemograficos:
        ...

    @abstractmethod
    def obtener_consejos_prevencion(self, enfermedad: str) -> str:
        ...

    @abstractmethod
    def listar_campanas(self) -> List[Campania]:
        ...

    @abstractmethod
    def registrar_campana(self, campania: Campania) -> None:
        ...

    @abstractmethod
    def eliminar_campana(self, nombre: str) -> None:
        ...

class ConsultarSalud(ABC):
    @abstractmethod
    def ejecutar(self, enfermedad: str) -> ResultadoConsulta:
        ...
