import os
from Dominio.consultar_y_analizar_salud import ObtenerDatosSaludYAnalizar
from Dominio.recomendaciones import GeneradorRecomendacionesLocal
from Adaptadores.Secundarios.Api.disease_adaptador import DiseaseAdapter
from Adaptadores.Secundarios.Persistencia.adaptadores_sqlite import (
    AdaptadorSqliteEnfermedades,
    AdaptadorSqliteHistorial,
    AdaptadorSqliteCampanias,
)
from Adaptadores.Primarios.interfaz_streamlit import StreamlitUI


def crear_aplicacion() -> StreamlitUI:
    ruta_bd = os.path.join(os.path.dirname(__file__), "..", "data_backup.db")

    disease_adapter = DiseaseAdapter()

    adaptador_enfermedades = AdaptadorSqliteEnfermedades(ruta_bd)
    adaptador_historial = AdaptadorSqliteHistorial(ruta_bd)
    adaptador_campanias = AdaptadorSqliteCampanias(ruta_bd)

    servicio_recomendaciones = GeneradorRecomendacionesLocal()

    caso_uso = ObtenerDatosSaludYAnalizar(
        servicio_enfermedades=disease_adapter,
        puerto_enfermedades=adaptador_enfermedades,
        puerto_historial=adaptador_historial,
        servicio_recomendaciones=servicio_recomendaciones,
    )

    app = StreamlitUI(
        caso_uso=caso_uso,
        puerto_campanias=adaptador_campanias,
    )

    return app
