import streamlit as st
from Ensamblaje.contenedor import crear_aplicacion
from Adaptadores.Primarios.interfaz_streamlit import inyectar_css_personalizado

st.set_page_config(page_title="Nicaragua Health Insights", layout="wide", page_icon="🏥")
inyectar_css_personalizado("Estilos/estilos.css")

app = crear_aplicacion()
app.ejecutar()
