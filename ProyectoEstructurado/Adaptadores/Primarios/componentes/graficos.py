import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from Dominio.entidades import ResultadoConsulta


def graficar_tendencia_casos(resultado: ResultadoConsulta):
    if not resultado.historial:
        st.info("No hay datos historicos para graficar.")
        return
    df = pd.DataFrame([{
        "Fecha": r.fecha,
        "Casos": r.casos,
        "Recuperados": r.recuperados,
        "Fallecidos": r.fallecidos
    } for r in resultado.historial[-90:]])
    df["Fecha"] = pd.to_datetime(df["Fecha"], errors="coerce")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df["Fecha"], y=df["Casos"], mode="lines", name="Casos", line=dict(color="#00897B", width=2)))
    fig.add_trace(go.Scatter(x=df["Fecha"], y=df["Recuperados"], mode="lines", name="Recuperados", line=dict(color="#43A047", width=2)))
    fig.add_trace(go.Scatter(x=df["Fecha"], y=df["Fallecidos"], mode="lines", name="Fallecidos", line=dict(color="#E53935", width=2)))
    fig.update_layout(
        title="Tendencia de Casos (Ultimos 90 dias)",
        xaxis_title="Fecha", yaxis_title="Cantidad",
        hovermode="x unified", template="plotly_white",
        height=400, margin=dict(l=20, r=20, t=40, b=20)
    )
    st.plotly_chart(fig, use_container_width=True)


def graficar_distribucion_genero(resultado: ResultadoConsulta):
    if not resultado.demograficos or not resultado.demograficos.genero:
        return
    df = pd.DataFrame(resultado.demograficos.genero)
    fig = px.pie(df, values="Casos", names="Sexo",
                 title="Distribucion por Genero",
                 color_discrete_sequence=["#00897B", "#E91E63"],
                 hole=0.4)
    fig.update_layout(height=300, margin=dict(l=10, r=10, t=30, b=10))
    st.plotly_chart(fig, use_container_width=True)


def graficar_distribucion_edad(resultado: ResultadoConsulta):
    if not resultado.demograficos or not resultado.demograficos.edad:
        return
    df = pd.DataFrame(resultado.demograficos.edad)
    fig = px.bar(df, x="Rango", y="Reportes",
                 title="Distribucion por Edad",
                 color="Reportes",
                 color_continuous_scale="Teal",
                 text_auto=".2s")
    fig.update_layout(height=300, margin=dict(l=10, r=10, t=30, b=10))
    st.plotly_chart(fig, use_container_width=True)


def graficar_mapa_calor_departamentos(resultado: ResultadoConsulta):
    if not resultado.demograficos or not resultado.demograficos.departamento:
        return
    df = pd.DataFrame(resultado.demograficos.departamento)
    fig = px.bar(df, x="Departamento", y="Casos",
                 title="Casos por Departamento",
                 color="Casos",
                 color_continuous_scale="Reds",
                 text_auto=".2s")
    fig.update_layout(height=350, margin=dict(l=10, r=10, t=30, b=10))
    st.plotly_chart(fig, use_container_width=True)