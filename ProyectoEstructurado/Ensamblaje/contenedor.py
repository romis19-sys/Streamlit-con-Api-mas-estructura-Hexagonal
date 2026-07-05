from Dominio.consultar_y_analizar_salud import ObtenerDatosSaludYAnalizar
from Dominio.recomendaciones import GeneradorRecomendacionesLocal
from Adaptadores.Secundarios.Api.disease_adaptador import DiseaseAdapter
from Adaptadores.Secundarios.Api.proveedores import (
    CovidProveedor, DengueProveedor, MalariaProveedor, ZikaProveedor, ChikungunyaProveedor,
)
from Adaptadores.Secundarios.Persistencia.sqlite_enfermedades import AdaptadorSqliteEnfermedades
from Adaptadores.Secundarios.Persistencia.sqlite_historial import AdaptadorSqliteHistorial
from Adaptadores.Secundarios.Persistencia.sqlite_campanias import AdaptadorSqliteCampanias
from Adaptadores.Primarios.interfaz_streamlit import StreamlitUI
from Configuracion.ajustes import RUTA_BASE_DATOS
from Utilidades.conexion import VerificadorConectividad


def crear_aplicacion() -> StreamlitUI:
    ruta_bd = RUTA_BASE_DATOS

    proveedores = {
        "COVID-19": CovidProveedor(),
        "Dengue": DengueProveedor(),
        "Malaria": MalariaProveedor(),
        "Zika": ZikaProveedor(),
        "Chikungunya": ChikungunyaProveedor(),
    }
    disease_adapter = DiseaseAdapter(proveedores=proveedores)

    adaptador_enfermedades = AdaptadorSqliteEnfermedades(ruta_bd)
    adaptador_historial = AdaptadorSqliteHistorial(ruta_bd)
    adaptador_campanias = AdaptadorSqliteCampanias(ruta_bd)

    servicio_recomendaciones = GeneradorRecomendacionesLocal()

    verificador = VerificadorConectividad()

    caso_uso = ObtenerDatosSaludYAnalizar(
        servicio_enfermedades=disease_adapter,
        puerto_enfermedades=adaptador_enfermedades,
        puerto_historial=adaptador_historial,
        servicio_recomendaciones=servicio_recomendaciones,
        verificador_conectividad=verificador,
    )

    app = StreamlitUI(
        caso_uso=caso_uso,
        puerto_campanias=adaptador_campanias,
    )

    return app
