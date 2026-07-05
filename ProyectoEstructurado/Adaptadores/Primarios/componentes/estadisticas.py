import streamlit as st
import plotly.graph_objects as go
from Dominio.entidades import ResultadoConsulta


def mostrar_estadisticas(resultado: ResultadoConsulta):
    if not resultado.estadisticas:
        return
    est = resultado.estadisticas

    col1, col2 = st.columns(2)

    with col1:
        fig = go.Figure()
        fig.add_trace(go.Bar(
            name="Metricas",
            x=["Totales", "Media", "Mediana", "Desv. Estandar"],
            y=[est.get("total_casos", 0), est.get("media_casos", 0),
               est.get("mediana_casos", 0), est.get("desviacion_estandar", 0)],
            marker_color=["#00897B", "#00897B", "#1E88E5", "#546E7A"]
        ))
        fig.update_layout(
            title="Metricas Descriptivas",
            height=300, margin=dict(l=20, r=20, t=40, b=20),
            template="plotly_white"
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = go.Figure()
        fig.add_trace(go.Bar(
            name="Comparacion",
            x=["Casos", "Recuperados", "Fallecidos"],
            y=[est.get("total_casos", 0), est.get("total_recuperados", 0),
               est.get("total_fallecidos", 0)],
            marker_color=["#00897B", "#43A047", "#E53935"]
        ))
        fig.update_layout(
            title="Distribucion de Casos",
            height=300, margin=dict(l=20, r=20, t=40, b=20),
            template="plotly_white"
        )
        st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns(2)

    with col3:
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=est.get("letalidad", 0),
            title={"text": "Letalidad (%)"},
            gauge={
                "axis": {"range": [0, 20]},
                "bar": {"color": "#E53935"},
                "steps": [
                    {"range": [0, 3], "color": "#E8F5E9"},
                    {"range": [3, 5], "color": "#FFF3E0"},
                    {"range": [5, 20], "color": "#FFEBEE"},
                ],
                "threshold": {
                    "line": {"color": "#E53935", "width": 4},
                    "thickness": 0.75, "value": est.get("letalidad", 0)
                }
            }
        ))
        fig.update_layout(height=250, margin=dict(l=20, r=20, t=30, b=10))
        st.plotly_chart(fig, use_container_width=True)

    with col4:
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=est.get("tasa_recuperacion", 0),
            title={"text": "Recuperacion (%)"},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "#43A047"},
                "steps": [
                    {"range": [0, 60], "color": "#FFEBEE"},
                    {"range": [60, 80], "color": "#FFF3E0"},
                    {"range": [80, 100], "color": "#E8F5E9"},
                ],
                "threshold": {
                    "line": {"color": "#43A047", "width": 4},
                    "thickness": 0.75, "value": est.get("tasa_recuperacion", 0)
                }
            }
        ))
        fig.update_layout(height=250, margin=dict(l=20, r=20, t=30, b=10))
        st.plotly_chart(fig, use_container_width=True)

    tendencia = est.get("tendencia", "N/A")
    if tendencia == "En aumento":
        st.error(f"Tendencia: {tendencia} — Se requieren medidas urgentes")
    elif tendencia == "En descenso":
        st.success(f"Tendencia: {tendencia} — Las medidas estan funcionando")
    else:
        st.info(f"Tendencia: {tendencia}")