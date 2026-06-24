from typing import List
from .entidades import ResumenEnfermedad, RegistroHistorico, DatosDemograficos, ResultadoConsulta
from .puertos import ServicioEnfermedades, PuertoEnfermedades, PuertoHistorial, ConsultaHistorial, ConsultarSalud, ServicioRecomendaciones
from .excepciones import ApiCaidaError, DatosNoEncontradosError
from .estadisticas import calcular_estadisticas
from Configuracion.ajustes import CONSEJOS_PREVENCION
from Utilidades.conexion import hay_internet


class ObtenerDatosSaludYAnalizar(ConsultarSalud):
    def __init__(
        self,
        servicio_enfermedades: ServicioEnfermedades,
        puerto_enfermedades: PuertoEnfermedades,
        puerto_historial: PuertoHistorial,
        servicio_recomendaciones: ServicioRecomendaciones,
    ):
        self._servicio_enfermedades = servicio_enfermedades
        self._puerto_enfermedades = puerto_enfermedades
        self._puerto_historial = puerto_historial
        self._servicio_recomendaciones = servicio_recomendaciones

    def ejecutar(self, enfermedad: str) -> ResultadoConsulta:
        online = hay_internet()
        modo_offline = False
        resumen = None
        historial = []
        demograficos = None
        consejo = CONSEJOS_PREVENCION.get(enfermedad, "Mantene habitos de higiene saludables.")
        recomendacion_ia = ""

        if online:
            try:
                resumen, historial = self._servicio_enfermedades.obtener_datos(enfermedad)
                demograficos = self._servicio_enfermedades.obtener_estadisticas_demograficas(enfermedad, resumen.casos if resumen else 0)
                if resumen:
                    self._puerto_enfermedades.guardar_datos(enfermedad, resumen, historial)
                consejo = self._servicio_enfermedades.obtener_consejos_prevencion(enfermedad)
            except (ApiCaidaError, ConnectionError, TimeoutError, Exception):
                modo_offline = True

        if modo_offline or not online:
            try:
                resumen, historial = self._puerto_enfermedades.cargar_datos(enfermedad)
                if resumen:
                    demograficos = self._servicio_enfermedades.obtener_estadisticas_demograficas(enfermedad, resumen.casos)
            except (DatosNoEncontradosError, Exception):
                resumen, historial = self._servicio_enfermedades.obtener_datos(enfermedad)
                demograficos = self._servicio_enfermedades.obtener_estadisticas_demograficas(enfermedad, resumen.casos if resumen else 0)

        if resumen:
            recomendacion_ia = self._servicio_recomendaciones.generar(enfermedad, resumen)

        estadisticas = calcular_estadisticas(historial) if historial else {}

        if resumen:
            consulta = ConsultaHistorial(
                fecha=str(__import__("datetime").datetime.now()),
                enfermedad=enfermedad,
                casos=resumen.casos,
                estado="Online" if not modo_offline else "Offline"
            )
            try:
                self._puerto_historial.guardar_consulta(consulta)
            except Exception:
                pass

        resultado = ResultadoConsulta(
            enfermedad=enfermedad,
            resumen=resumen,
            historial=historial,
            demograficos=demograficos,
            consejo_prevencion=consejo,
            recomendacion_ia=recomendacion_ia,
            modo_offline=modo_offline,
            estadisticas=estadisticas,
        )
        return resultado

    def obtener_lista_enfermedades(self) -> List[str]:
        return self._servicio_enfermedades.obtener_lista_enfermedades()
