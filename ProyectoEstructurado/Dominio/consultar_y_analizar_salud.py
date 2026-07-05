from datetime import datetime
from typing import List, Optional, Tuple
from .entidades import ResumenEnfermedad, RegistroHistorico, DatosDemograficos, ResultadoConsulta
from .puertos import (
    ServicioEnfermedades, PuertoEnfermedades, PuertoHistorial,
    ConsultaHistorial, ConsultarSalud, ServicioRecomendaciones, ConectividadPort,
)
from .excepciones import ApiCaidaError, DatosNoEncontradosError
from .estadisticas import calcular_estadisticas
from Configuracion.ajustes import CONSEJOS_PREVENCION, ESTRATEGIA_FALLBACK


class ObtenerDatosSaludYAnalizar(ConsultarSalud):
    def __init__(
        self,
        servicio_enfermedades: ServicioEnfermedades,
        puerto_enfermedades: PuertoEnfermedades,
        puerto_historial: PuertoHistorial,
        servicio_recomendaciones: ServicioRecomendaciones,
        verificador_conectividad: Optional[ConectividadPort] = None,
    ):
        self._servicio_enfermedades = servicio_enfermedades
        self._puerto_enfermedades = puerto_enfermedades
        self._puerto_historial = puerto_historial
        self._servicio_recomendaciones = servicio_recomendaciones
        self._verificador_conectividad = verificador_conectividad

    def _obtener_datos_desde_api(self, enfermedad: str) -> dict:
        resumen, historial = self._servicio_enfermedades.obtener_datos(enfermedad)
        if resumen:
            demograficos = self._servicio_enfermedades.obtener_estadisticas_demograficas(enfermedad, resumen.casos)
            self._puerto_enfermedades.guardar_datos(enfermedad, resumen, historial)
        else:
            demograficos = None
        consejo = self._servicio_enfermedades.obtener_consejos_prevencion(enfermedad)
        return {"resumen": resumen, "historial": historial, "demograficos": demograficos, "consejo": consejo}

    def _obtener_datos_desde_cache(self, enfermedad: str) -> dict:
        resumen, historial = self._puerto_enfermedades.cargar_datos(enfermedad)
        demograficos = self._servicio_enfermedades.obtener_estadisticas_demograficas(enfermedad, resumen.casos if resumen else 0) if resumen else None
        return {"resumen": resumen, "historial": historial, "demograficos": demograficos, "consejo": None}

    def _obtener_datos_simulados(self, enfermedad: str) -> dict:
        resumen, historial = self._servicio_enfermedades.obtener_datos(enfermedad)
        demograficos = self._servicio_enfermedades.obtener_estadisticas_demograficas(enfermedad, resumen.casos if resumen else 0) if resumen else None
        return {"resumen": resumen, "historial": historial, "demograficos": demograficos, "consejo": None}

    def _obtener_datos(self, enfermedad: str) -> dict:
        online = self._verificador_conectividad.hay_internet() if self._verificador_conectividad else False

        for fuente in ESTRATEGIA_FALLBACK:
            if fuente == "online" and online:
                try:
                    return {**self._obtener_datos_desde_api(enfermedad), "modo_offline": False}
                except (ApiCaidaError, ConnectionError, TimeoutError, Exception):
                    continue
            elif fuente == "sqlite":
                try:
                    return {**self._obtener_datos_desde_cache(enfermedad), "modo_offline": True}
                except (DatosNoEncontradosError, Exception):
                    continue
            elif fuente == "simulacion":
                return {**self._obtener_datos_simulados(enfermedad), "modo_offline": True}

        return {"resumen": None, "historial": [], "demograficos": None, "consejo": None, "modo_offline": True}

    def _guardar_historial_consulta(self, enfermedad: str, resumen: Optional[ResumenEnfermedad], modo_offline: bool) -> None:
        if not resumen:
            return
        consulta = ConsultaHistorial(
            fecha=str(datetime.now()),
            enfermedad=enfermedad,
            casos=resumen.casos,
            estado="Online" if not modo_offline else "Offline"
        )
        try:
            self._puerto_historial.guardar_consulta(consulta)
        except Exception:
            pass

    def ejecutar(self, enfermedad: str) -> ResultadoConsulta:
        datos = self._obtener_datos(enfermedad)
        resumen = datos["resumen"]
        historial = datos["historial"]
        demograficos = datos["demograficos"]
        consejo = datos.get("consejo") or CONSEJOS_PREVENCION.get(enfermedad, "Mantene habitos de higiene saludables.")
        modo_offline = datos["modo_offline"]

        recomendacion_ia = self._servicio_recomendaciones.generar(enfermedad, resumen) if resumen else ""

        estadisticas = calcular_estadisticas(historial) if historial else {}

        self._guardar_historial_consulta(enfermedad, resumen, modo_offline)

        return ResultadoConsulta(
            enfermedad=enfermedad,
            resumen=resumen,
            historial=historial,
            demograficos=demograficos,
            consejo_prevencion=consejo,
            recomendacion_ia=recomendacion_ia,
            modo_offline=modo_offline,
            estadisticas=estadisticas,
        )

    def obtener_lista_enfermedades(self) -> List[str]:
        return self._servicio_enfermedades.obtener_lista_enfermedades()
