import streamlit as st
from Dominio.entidades import ResultadoConsulta


def mostrar_panel_lateral(resultado: ResultadoConsulta):
    st.markdown("## Analisis Actual")
    if resultado.modo_offline:
        st.warning("Modo offline - Datos de cache local")
    else:
        st.success("Datos en linea")

    st.markdown("### Recomendacion")
    st.info(resultado.recomendacion_ia)

    st.markdown("### Prevencion")
    st.success(resultado.consejo_prevencion)

    if resultado.estadisticas and resultado.estadisticas.get("tendencia"):
        tendencia = resultado.estadisticas["tendencia"]
        if tendencia == "En aumento":
            st.error("Tendencia: En aumento - Se requieren medidas urgentes")
        elif tendencia == "En descenso":
            st.success("Tendencia: En descenso - Las medidas estan funcionando")
        else:
            st.info("Tendencia: Estable")