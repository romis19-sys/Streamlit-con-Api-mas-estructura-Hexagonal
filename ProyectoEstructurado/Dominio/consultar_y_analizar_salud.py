from typing import List, Optional
from .entidades import ResumenEnfermedad, RegistroHistorico, DatosDemograficos, ResultadoConsulta
from .puertos import ServicioEnfermedades, ServicioIA, PuertoEnfermedades, PuertoHistorial, ConsultaHistorial
from .excepciones import ApiCaidaError, DatosNoEncontradosError
from .estadisticas import calcular_estadisticas
from Configuracion.ajustes import CONSEJOS_PREVENCION

class ObtenerDatosSaludYAnalizar:
    def __init__(
        self,
        servicio_enfermedades: ServicioEnfermedades,
        servicio_ia: Optional[ServicioIA],
        puerto_enfermedades: PuertoEnfermedades,
        puerto_historial: PuertoHistorial,
    ):
        self._servicio_enfermedades = servicio_enfermedades
        self._servicio_ia = servicio_ia
        self._puerto_enfermedades = puerto_enfermedades
        self._puerto_historial = puerto_historial

    def _hay_internet(self) -> bool:
        import socket
        try:
            socket.create_connection(("1.1.1.1", 80), timeout=3)
            return True
        except OSError:
            return False

    def _generar_recomendacion_local(self, enfermedad: str, resumen: ResumenEnfermedad) -> str:
        if resumen.activos > 10000:
            return f"ALERTA: {enfermedad} tiene {resumen.activos} casos activos. Se recomienda intensificar campañas de prevencion y realizar jornadas de fumigacion o vacunacion masiva."
        if resumen.fallecidos > 0 and (resumen.fallecidos / resumen.casos * 100) > 5:
            return f"ATENCION: La tasa de letalidad de {enfermedad} es elevada. Fortalecer la atencion hospitalaria y el seguimiento de casos."
        return f"{enfermedad} se mantiene bajo control. Continuar con las medidas de prevencion establecidas."

    def ejecutar(self, enfermedad: str) -> ResultadoConsulta:
        online = self._hay_internet()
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
            recomendacion_ia = self._generar_recomendacion_local(enfermedad, resumen)

            if online and self._servicio_ia:
                try:
                    recomendacion_ia = self._servicio_ia.generar_recomendacion(enfermedad, resumen)
                except Exception:
                    pass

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

    def chatear_con_ia(self, enfermedad: str, mensaje: str, contexto: str) -> str:
        if self._servicio_ia:
            return self._servicio_ia.chat(enfermedad, mensaje, contexto)
        return "El asistente IA no esta disponible en modo offline."
