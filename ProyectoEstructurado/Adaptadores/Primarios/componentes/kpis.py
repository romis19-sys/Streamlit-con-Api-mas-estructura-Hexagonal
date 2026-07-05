import streamlit as st
from typing import List
from Dominio.entidades import KPI, ResumenEnfermedad


def generar_kpis(resumen: ResumenEnfermedad) -> List[KPI]:
    return [
        KPI(nombre="Casos Totales", valor=f"{resumen.casos:,}", color=(0, 137, 123)),
        KPI(nombre="Recuperados", valor=f"{resumen.recuperados:,}", color=(67, 160, 71)),
        KPI(nombre="Fallecidos", valor=f"{resumen.fallecidos:,}", color=(229, 57, 53)),
        KPI(nombre="Casos Activos", valor=f"{resumen.activos:,}", color=(30, 136, 229)),
    ]


def mostrar_kpis(resumen: ResumenEnfermedad):
    kpis = generar_kpis(resumen)
    cols = st.columns(4)
    for col, kpi in zip(cols, kpis):
        with col:
            estilo = f"color: rgb{kpi.color};" if kpi.color else ""
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">{kpi.nombre}</div>
                    <div class="metric-value" style="{estilo}">{kpi.valor}</div>
                </div>
            """, unsafe_allow_html=True)