# Nicaragua Health Insights - Arquitectura Hexagonal

## Descripcion
**Nicaragua Health Insights** es una plataforma de analisis estadistico avanzado disenada para visualizar y monitorear datos de salud publica en Nicaragua. El proyecto integra datos reales de la API disease.sh para el seguimiento del COVID-19 y utiliza algoritmos de simulacion estocastica para proyectar tendencias en otras enfermedades endemicas como el Dengue, Malaria, Zika y Chikungunya.

Este proyecto ha sido refactorizado siguiendo los principios de **Arquitectura Hexagonal** (Puertos y Adaptadores).

---

## Diagrama de Arquitectura

```
+---------------------------------------------------------------------+
|                        UI (Streamlit)                               |
|                    app.py - Solo presentacion                       |
+-----------------------------+---------------------------------------+
                              |  Llama a casos de uso
+-----------------------------v---------------------------------------+
|                    DOMINIO (consultar_y_analizar_salud.py)          |
|              ObtenerDatosSaludYAnalizar - Orquestador               |
+----------+---------------------+------------------+----------------+
           |                     |                  |
    ServicioEnfermedades   ServicioIA        PuertoEnfermedades
           |                     |                  |
+----------v--------+   +-------v-------+   +------v--------------+
| DiseaseAdapter    |   | GroqAdapter   |   | AdaptadorSqlite     |
| (disease.sh API)  |   | (IA/Llama 3)  |   | enfermedades       |
+-------------------+   +---------------+   +---------------------+
                                                     |
                                              +------v--------------+
                                              | SQLite (data_backup)|
                                              +---------------------+
```

### Flujo Normal
```
Streamlit (UI) -> Caso de Uso -> DiseaseAdapter (disease.sh) -> Datos
```

### Flujo Fallback
```
Streamlit (UI) -> Caso de Uso -> DiseaseAdapter (FALLA)
                                   |
                            AdaptadorSqliteEnfermedades (SQLite) -> Datos
```

---

## Estructura Hexagonal

```
ExamenFinal/
├── app.py                           # Entry point (Streamlit)
├── run_app.bat                      # Lanzador Windows
├── requirements.txt                 # Dependencias
├── .gitignore                       # Archivos ignorados
├── .env.example                     # Plantilla de variables de entorno
├── data_backup.db                   # Cache SQLite (se crea automaticamente)
│
├── Configuracion/                   # CONFIGURACION
│   └── ajustes.py                   # API Keys, lista enfermedades, umbrales
│
├── Dominio/                         # CAPA DE DOMINIO (nucleo puro)
│   ├── entidades.py                 # Dataclasses: Enfermedad, ResumenEnfermedad, Campania...
│   ├── puertos.py                   # Puertos (ABCs): ServicioEnfermedades, ServicioIA...
│   ├── excepciones.py               # Excepciones de dominio
│   ├── estadisticas.py              # Calculos estadisticos
│   └── consultar_y_analizar_salud.py # Caso de uso principal (orquestador)
│
├── Adaptadores/                     # CAPA DE ADAPTADORES
│   ├── Primarios/
│   │   └── interfaz_streamlit.py    # UI en Streamlit (adaptador de entrada)
│   └── Secundarios/
│       ├── Api/
│       │   ├── disease_adaptador.py # Adaptador API disease.sh
│       │   └── groq_adaptador.py    # Adaptador Groq (IA)
│       └── Persistencia/
│           ├── adaptadores_sqlite.py # Adaptadores SQLite (enfermedades, historial, campanas)
│           ├── mapeadores.py         # Mappers dominio <-> filas
│           └── sqlite_repositorio.py # Repositorio unificado SQLite
│
├── Ensamblaje/                      # COMPOSITION ROOT
│   └── contenedor.py                # Inyeccion de dependencias
│
├── Estilos/
│   └── estilos.css                  # Tema visual (rojo/azul)
│
├── Utilidades/
│   └── generador_pdf.py             # Generacion de reportes PDF
│
└── .streamlit/
    └── config.toml                  # Configuracion tema Streamlit
```

---

## Caracteristicas Principales
- **Dashboard Multienfermedad:** Soporte para COVID-19, Dengue, Malaria, Zika y Chikungunya.
- **Integracion de Datos Reales:** Consumo de APIs internacionales para datos historicos y actuales de COVID-19.
- **Simulacion Inteligente:** Generacion de datos demograficos y geograficos realistas basados en tendencias estacionales.
- **Mecanismo de Fallback:** Si la API externa falla, los datos se obtienen automaticamente desde la base de datos SQLite local.
- **Analisis Demografico:** Desglose de casos por sexo, rangos de edad y departamento.
- **Monitoreo Geografico:** Alertas por departamento para identificar focos de infeccion.
- **Metricas Clave:** Visualizacion rapida de casos totales, recuperados, fallecidos y casos activos.
- **Recomendaciones IA:** Integracion con Groq (Llama 3) para recomendaciones inteligentes.
- **Reportes PDF:** Generacion de diagnosticos y reportes estadisticos descargables.
- **Gestion de Campanas:** CRUD de campanas de salud publica.

---

## Tecnologias Utilizadas
- **Python 3.10+**: Lenguaje base del proyecto.
- **Streamlit**: Framework para la creacion de la interfaz web interactiva.
- **Pandas**: Procesamiento y manipulacion de estructuras de datos.
- **Plotly Express**: Generacion de graficos dinamicos y areas de tendencia.
- **Requests**: Gestion de peticiones HTTP a APIs externas.
- **NumPy**: Generacion de ruido y simulaciones matematicas.
- **SQLite3**: Base de datos local para almacenamiento y consultas offline.
- **fpdf2 + matplotlib**: Generacion de reportes PDF con graficos.
- **Groq API**: Inteligencia artificial para recomendaciones de salud.

---

## Instalacion y Ejecucion

### 1. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 2. Configurar variables de entorno (opcional)
```bash
cp .env.example .env
# Editar .env y agregar CLAVE_API_GROQ para recomendaciones IA
```

### 3. Ejecutar la aplicacion
```bash
streamlit run app.py
```
O haciendo doble clic en `run_app.bat`.

---

## Diseno y Estetica
La aplicacion utiliza un esquema de colores claro con tonos medicos:
- **Colores Primarios:** #c62828 (Rojo) y #1565c0 (Azul).
- **Tipografia:** Outfit (Google Fonts).
- **Componentes:** Tarjetas de metricas personalizadas con sombra.

---

*Nota: Los datos de enfermedades distintas al COVID-19 son generados mediante simulacion con fines demostrativos y academicos.*
