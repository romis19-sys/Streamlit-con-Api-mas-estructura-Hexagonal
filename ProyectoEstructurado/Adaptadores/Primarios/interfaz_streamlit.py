import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from typing import List, Optional
from Dominio.entidades import ResultadoConsulta, Campania, ResumenEnfermedad
from Dominio.puertos import PuertoCampanias
from Dominio.excepciones import CampaniaInvalidaError
from Dominio.consultar_y_analizar_salud import ObtenerDatosSaludYAnalizar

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

def _hay_internet() -> bool:
    import socket
    try:
        socket.create_connection(("1.1.1.1", 80), timeout=3)
        return True
    except OSError:
        return False

class StreamlitUI:
    def __init__(
        self,
        caso_uso: ObtenerDatosSaludYAnalizar,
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
        if "campanas" not in st.session_state:
            st.session_state.campanas = pd.DataFrame(columns=[
                "Nombre de Campana", "Departamento", "Enfermedad",
                "Poblacion Objetivo", "Estado"
            ])

    def _mostrar_kpis(self, resumen: ResumenEnfermedad):
        cols = st.columns(4)
        with cols[0]:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Casos Totales</div>
                    <div class="metric-value">{resumen.casos:,}</div>
                </div>
            """, unsafe_allow_html=True)
        with cols[1]:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Recuperados</div>
                    <div class="metric-value" style="color: #43A047;">{resumen.recuperados:,}</div>
                </div>
            """, unsafe_allow_html=True)
        with cols[2]:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Fallecidos</div>
                    <div class="metric-value" style="color: #E53935;">{resumen.fallecidos:,}</div>
                </div>
            """, unsafe_allow_html=True)
        with cols[3]:
            st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Casos Activos</div>
                    <div class="metric-value" style="color: #1E88E5;">{resumen.activos:,}</div>
                </div>
            """, unsafe_allow_html=True)

    def _graficar_tendencia_casos(self, resultado: ResultadoConsulta):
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

    def _graficar_distribucion_genero(self, resultado: ResultadoConsulta):
        if not resultado.demograficos or not resultado.demograficos.genero:
            return
        df = pd.DataFrame(resultado.demograficos.genero)
        fig = px.pie(df, values="Casos", names="Sexo",
                     title="Distribucion por Genero",
                     color_discrete_sequence=["#00897B", "#E91E63"],
                     hole=0.4)
        fig.update_layout(height=300, margin=dict(l=10, r=10, t=30, b=10))
        st.plotly_chart(fig, use_container_width=True)

    def _graficar_distribucion_edad(self, resultado: ResultadoConsulta):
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

    def _graficar_mapa_calor_departamentos(self, resultado: ResultadoConsulta):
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

    def _mostrar_estadisticas(self, resultado: ResultadoConsulta):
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

    def _panel_lateral_analisis(self, resultado: ResultadoConsulta):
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
            self._mostrar_kpis(resultado.resumen)

            tab1, tab2, tab3 = st.tabs(["Tendencias", "Demografia", "Estadisticas"])

            with tab1:
                self._graficar_tendencia_casos(resultado)
            with tab2:
                col_izq, col_der = st.columns(2)
                with col_izq:
                    self._graficar_distribucion_genero(resultado)
                    self._graficar_distribucion_edad(resultado)
                with col_der:
                    self._graficar_mapa_calor_departamentos(resultado)
            with tab3:
                self._mostrar_estadisticas(resultado)

        elif resultado and not resultado.resumen:
            st.warning("No se encontraron datos para la enfermedad seleccionada.")

        with st.sidebar:
            st.markdown("---")
            self._panel_lateral_analisis(resultado) if resultado else None

    def _tab_gestion_campanas(self):
        st.markdown("# Gestion de Campañas de Salud")
        col1, col2 = st.columns([2, 1])

        with col2:
            st.markdown("### Nueva Campana")
            with st.form("form_campana"):
                nombre = st.text_input("Nombre de la Campana")
                depto = st.selectbox("Departamento", [
                    "Managua", "Leon", "Matagalpa", "Esteli", "Chinandega",
                    "Masaya", "Granada", "Jinotega", "Rivas", "Carazo"
                ])
                enf = st.selectbox("Enfermedad", self._enfermedades)
                poblacion = st.number_input("Poblacion Objetivo", min_value=1000, step=1000)
                estado = st.selectbox("Estado", ["Activa", "Finalizada", "En pausa"])
                submitted = st.form_submit_button("Registrar Campana", type="primary", use_container_width=True)
                if submitted:
                    if not nombre.strip():
                        st.error("El nombre no puede estar vacio")
                    else:
                        try:
                            campania = Campania(
                                nombre=nombre, departamento=depto,
                                enfermedad=enf, poblacion_objetivo=poblacion, estado=estado
                            )
                            if self._puerto_campanias:
                                self._puerto_campanias.registrar_campana(campania)
                                df_nueva = pd.DataFrame([{
                                    "Nombre de Campana": nombre,
                                    "Departamento": depto,
                                    "Enfermedad": enf,
                                    "Poblacion Objetivo": poblacion,
                                    "Estado": estado
                                }])
                                st.session_state.campanas = pd.concat(
                                    [st.session_state.campanas, df_nueva], ignore_index=True
                                )
                                st.success("Campana registrada exitosamente!")
                                st.rerun()
                        except CampaniaInvalidaError as e:
                            st.error(str(e))

        with col1:
            st.markdown("### Campañas Registradas")
            if self._puerto_campanias:
                try:
                    campanas = self._puerto_campanias.listar_campanas()
                    if campanas:
                        df_camp = pd.DataFrame([{
                            "Nombre de Campana": c.nombre,
                            "Departamento": c.departamento,
                            "Enfermedad": c.enfermedad,
                            "Poblacion Objetivo": c.poblacion_objetivo,
                            "Estado": c.estado
                        } for c in campanas])
                        st.session_state.campanas = df_camp
                except Exception:
                    pass

            if not st.session_state.campanas.empty:
                filtro_enf = st.selectbox("Filtrar por enfermedad", ["Todas"] + self._enfermedades)
                df_filtro = st.session_state.campanas
                if filtro_enf != "Todas":
                    df_filtro = df_filtro[df_filtro["Enfermedad"] == filtro_enf]
                st.dataframe(df_filtro, use_container_width=True, hide_index=True)

                col_eliminar = st.columns([3, 1])
                with col_eliminar[0]:
                    campana_eliminar = st.selectbox(
                        "Seleccione campana a eliminar",
                        df_filtro["Nombre de Campana"].tolist()
                    )
                with col_eliminar[1]:
                    if st.button("Eliminar", type="secondary", use_container_width=True):
                        if self._puerto_campanias:
                            self._puerto_campanias.eliminar_campana(campana_eliminar)
                            st.session_state.campanas = st.session_state.campanas[
                                st.session_state.campanas["Nombre de Campana"] != campana_eliminar
                            ]
                            st.success(f"Campana '{campana_eliminar}' eliminada")
                            st.rerun()
            else:
                st.info("No hay campañas registradas.")

    def _tab_informes(self):
        st.markdown("# Informes Dinamicos")
        if st.session_state.resultado and st.session_state.resultado.resumen:
            resultado = st.session_state.resultado
            st.markdown(f"## Informe de {resultado.enfermedad}")
            self._mostrar_kpis(resultado.resumen)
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
