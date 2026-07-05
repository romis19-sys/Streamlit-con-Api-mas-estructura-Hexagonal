import streamlit as st
import pandas as pd
from typing import List, Optional
from Dominio.entidades import Campania
from Dominio.puertos import PuertoCampanias
from Dominio.excepciones import CampaniaInvalidaError
from Configuracion.ajustes import DEPARTAMENTOS_NICARAGUA


def mostrar_formulario_campana(enfermedades: List[str], puerto_campanias: Optional[PuertoCampanias]):
    st.markdown("### Nueva Campana")
    with st.form("form_campana"):
        nombre = st.text_input("Nombre de la Campana")
        depto = st.selectbox("Departamento", DEPARTAMENTOS_NICARAGUA)
        enf = st.selectbox("Enfermedad", enfermedades)
        poblacion = st.number_input("Poblacion Objetivo", min_value=1000, step=1000)
        estado = st.selectbox("Estado", ["Activa", "Finalizada", "En pausa"])
        submitted = st.form_submit_button("Registrar Campaña", type="primary", use_container_width=True)
        if submitted:
            if not nombre.strip():
                st.error("El nombre no puede estar vacio")
            else:
                try:
                    campania = Campania(
                        nombre=nombre, departamento=depto,
                        enfermedad=enf, poblacion_objetivo=poblacion, estado=estado
                    )
                    if puerto_campanias:
                        puerto_campanias.registrar_campana(campania)
                        st.success("Campana registrada exitosamente!")
                        st.rerun()
                except CampaniaInvalidaError as e:
                    st.error(str(e))


def mostrar_lista_campanas(enfermedades: List[str], puerto_campanias: Optional[PuertoCampanias]):
    st.markdown("### Campañas Registradas")
    campanas_data = []
    if puerto_campanias:
        try:
            campanas = puerto_campanias.listar_campanas()
            campanas_data = [{
                "Nombre de Campana": c.nombre,
                "Departamento": c.departamento,
                "Enfermedad": c.enfermedad,
                "Poblacion Objetivo": c.poblacion_objetivo,
                "Estado": c.estado
            } for c in campanas]
        except Exception:
            pass

    if "campanas" not in st.session_state:
        st.session_state.campanas = pd.DataFrame(columns=[
            "Nombre de Campana", "Departamento", "Enfermedad",
            "Poblacion Objetivo", "Estado"
        ])

    if campanas_data:
        st.session_state.campanas = pd.DataFrame(campanas_data)

    if not st.session_state.campanas.empty:
        filtro_enf = st.selectbox("Filtrar por enfermedad", ["Todas"] + enfermedades)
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
                if puerto_campanias:
                    puerto_campanias.eliminar_campana(campana_eliminar)
                    st.session_state.campanas = st.session_state.campanas[
                        st.session_state.campanas["Nombre de Campana"] != campana_eliminar
                    ]
                    st.success(f"Campana '{campana_eliminar}' eliminada")
                    st.rerun()
    else:
        st.info("No hay campañas registradas.")