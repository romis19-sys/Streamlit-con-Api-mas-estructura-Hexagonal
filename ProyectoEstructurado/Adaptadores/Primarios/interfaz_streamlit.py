import streamlit as st
import pandas as pd
from typing import Optional
from Dominio.entidades import ResumenEnfermedad
from Dominio.puertos import ConsultarSalud, PuertoCampanias, PuertoUI
from .componentes import kpis, graficos, estadisticas, paneles, formularios


def inyectar_css_personalizado(ruta: str):
    try:
        with open(ruta, encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        st.markdown("""
            <style>
                .stApp { background-color: #F5FAFA; }
                .st-emotion-cache-1p1m4al { background-color: #00897B; }
                .st-emotion-cache-1v7mn5x { color: white; }
                .main .block-container { padding: 2rem; }
            </style>
        """, unsafe_allow_html=True)


class StreamlitUI(PuertoUI):
    def __init__(
        self,
        caso_uso: ConsultarSalud,
        puerto_campanias: Optional[PuertoCampanias] = None,
    ):
        self._caso_uso = caso_uso
        self._puerto_campanias = puerto_campanias
        self._enfermedades = caso_uso.obtener_lista_enfermedades()
        self._inicializar_estado()

    def _inicializar_estado(self):
        if "resultado" not in st.session_state:
            st.session_state.resultado = None
        if "enfermedad_actual" not in st.session_state:
            st.session_state.enfermedad_actual = self._enfermedades[0] if self._enfermedades else ""

    def _tab_dashboard(self):
        st.markdown("# Nicaragua Health Insights")
        st.markdown("### Dashboard de Enfermedades")

        enfermedad = st.sidebar.selectbox(
            "Seleccione una enfermedad",
            self._enfermedades,
            index=self._enfermedades.index(st.session_state.enfermedad_actual)
            if st.session_state.enfermedad_actual in self._enfermedades else 0
        )

        col1, col2 = st.sidebar.columns([1, 1])
        with col1:
            analizar = st.button("Analizar", type="primary", use_container_width=True)
        with col2:
            limpiar = st.button("Limpiar", use_container_width=True)

        if limpiar:
            st.session_state.resultado = None
            st.rerun()

        if analizar:
            with st.spinner(f"Analizando datos de {enfermedad}..."):
                st.session_state.enfermedad_actual = enfermedad
                try:
                    st.session_state.resultado = self._caso_uso.ejecutar(enfermedad)
                except Exception as e:
                    st.error(f"Error al analizar: {e}")

        resultado = st.session_state.resultado
        if resultado and resultado.resumen:
            kpis.mostrar_kpis(resultado.resumen)

            tab1, tab2, tab3 = st.tabs(["Tendencias", "Demografia", "Estadisticas"])

            with tab1:
                graficos.graficar_tendencia_casos(resultado)
            with tab2:
                col_izq, col_der = st.columns(2)
                with col_izq:
                    graficos.graficar_distribucion_genero(resultado)
                    graficos.graficar_distribucion_edad(resultado)
                with col_der:
                    graficos.graficar_mapa_calor_departamentos(resultado)
            with tab3:
                estadisticas.mostrar_estadisticas(resultado)

        elif resultado and not resultado.resumen:
            st.warning("No se encontraron datos para la enfermedad seleccionada.")

        with st.sidebar:
            st.markdown("---")
            paneles.mostrar_panel_lateral(resultado) if resultado else None

    def _tab_gestion_campanas(self):
        st.markdown("# Gestion de Campañas de Salud")
        col1, col2 = st.columns([2, 1])

        with col2:
            formularios.mostrar_formulario_campana(self._enfermedades, self._puerto_campanias)

        with col1:
            formularios.mostrar_lista_campanas(self._enfermedades, self._puerto_campanias)

    def _tab_informes(self):
        st.markdown("# Informes Dinamicos")
        if st.session_state.resultado and st.session_state.resultado.resumen:
            resultado = st.session_state.resultado
            st.markdown(f"## Informe de {resultado.enfermedad}")
            kpis.mostrar_kpis(resultado.resumen)
            if resultado.estadisticas:
                st.markdown("### Indicadores Clave")
                est = resultado.estadisticas
                cols = st.columns(3)
                with cols[0]:
                    st.metric("Letalidad", f"{est.get('letalidad', 0):.2f}%",
                              delta=f"{'Alta' if est.get('letalidad', 0) > 5 else 'Normal'}")
                with cols[1]:
                    st.metric("Recuperacion", f"{est.get('tasa_recuperacion', 0):.2f}%",
                              delta=f"{'Buena' if est.get('tasa_recuperacion', 0) > 80 else 'Regular'}")
                with cols[2]:
                    st.metric("Tendencia", est.get("tendencia", "N/A"))
        else:
            st.info("Seleccione una enfermedad en el Dashboard y haga clic en 'Analizar' para generar informes.")

    def ejecutar(self):
        tab1, tab2, tab3 = st.tabs(["Dashboard Principal", "Gestion de Campañas", "Informes Dinamicos"])
        with tab1:
            self._tab_dashboard()
        with tab2:
            self._tab_gestion_campanas()
        with tab3:
            self._tab_informes()