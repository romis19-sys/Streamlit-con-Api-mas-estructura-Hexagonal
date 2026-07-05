import os

CLAVE_API_DISEASE = os.environ.get("CLAVE_API_DISEASE", "")

ENFERMEDADES = [
    "COVID-19", "Dengue", "Malaria", "Zika", "Chikungunya"
]

DEPARTAMENTOS_NICARAGUA = [
    "Managua", "Leon", "Matagalpa", "Esteli", "Chinandega",
    "Masaya", "Granada", "Jinotega", "Rivas", "Carazo",
    "Boaco", "Chontales", "Madriz", "Nueva Segovia",
    "Rio San Juan", "RACCN", "RACCS"
]

UMBRALES_SALUD = {
    "letalidad_max": 5.0,
    "tasa_recuperacion_min": 80.0,
    "casos_activos_alerta": 10000,
    "brote_rapido": 20.0
}

RUTA_BASE_DATOS = os.environ.get("RUTA_BASE_DATOS", "data_backup.db")

ESTRATEGIA_FALLBACK = ["online", "sqlite", "simulacion"]

PROPORCIONES_EDAD_POR_ENFERMEDAD = {
    "Dengue": [0.45, 0.30, 0.15, 0.10],
}

PROPORCIONES_EDAD_DEFAULT = [0.15, 0.45, 0.30, 0.10]

RANGOS_EDAD = ["0-18", "19-40", "41-60", "60+"]

CONSEJOS_PREVENCION = {
    "COVID-19": "Lavate las manos frecuentemente, usa mascarilla en espacios cerrados y mantene el esquema de vacunacion al dia.",
    "Dengue": "Elimina criaderos de mosquitos en recipientes con agua, usa repelente y mosquiteros en zonas de alto riesgo.",
    "Malaria": "Usa ropa de manga larga, repelente y dormi bajo mosquiteros impregnados con insecticida.",
    "Zika": "Evita la picadura del mosquito Aedes aegypti y utiliza proteccion en relaciones sexuales si sospechas de infeccion.",
    "Chikungunya": "Elimina aguas estancadas cerca de tu hogar y aplica larvicidas en depositos de agua no potabilizada."
}
