import os
from Dominio.consultar_y_analizar_salud import ObtenerDatosSaludYAnalizar
from Adaptadores.Secundarios.Api.disease_adaptador import DiseaseAdapter
from Adaptadores.Secundarios.Api.groq_adaptador import GroqAdapter
from Adaptadores.Secundarios.Persistencia.adaptadores_sqlite import (
    AdaptadorSqliteEnfermedades,
    AdaptadorSqliteHistorial,
    AdaptadorSqliteCampanias,
)
from Adaptadores.Primarios.interfaz_streamlit import StreamlitUI

def crear_aplicacion() -> StreamlitUI:
    ruta_bd = os.path.join(os.path.dirname(__file__), "..", "data_backup.db")

    disease_adapter = DiseaseAdapter()
    groq_adapter = GroqAdapter()

    adaptador_enfermedades = AdaptadorSqliteEnfermedades(ruta_bd)
    adaptador_historial = AdaptadorSqliteHistorial(ruta_bd)
    adaptador_campanias = AdaptadorSqliteCampanias(ruta_bd)

    caso_uso = ObtenerDatosSaludYAnalizar(
        servicio_enfermedades=disease_adapter,
        servicio_ia=groq_adapter,
        puerto_enfermedades=adaptador_enfermedades,
        puerto_historial=adaptador_historial,
    )

    app = StreamlitUI(
        caso_uso=caso_uso,
        puerto_campanias=adaptador_campanias,
    )

    return app
