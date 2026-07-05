import sqlite3
import os
from typing import List, Tuple, Optional
from Dominio.entidades import ResumenEnfermedad, RegistroHistorico
from Dominio.puertos import PuertoEnfermedades
from Dominio.excepciones import DatosNoEncontradosError


class _BaseSqlite:
    def __init__(self, ruta_bd: str):
        self._ruta_bd = ruta_bd
        self._inicializar()

    def _conectar(self):
        conn = sqlite3.connect(self._ruta_bd)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def _inicializar(self):
        conn = self._conectar()
        cursor = conn.cursor()
        cursor.executescript("""
            CREATE TABLE IF NOT EXISTS enfermedades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL UNIQUE,
                descripcion TEXT DEFAULT ''
            );
            CREATE TABLE IF NOT EXISTS resumen_enfermedades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                enfermedad_id INTEGER NOT NULL,
                total_casos INTEGER DEFAULT 0,
                total_recuperados INTEGER DEFAULT 0,
                total_fallecidos INTEGER DEFAULT 0,
                total_activos INTEGER DEFAULT 0,
                FOREIGN KEY (enfermedad_id) REFERENCES enfermedades(id)
            );
            CREATE TABLE IF NOT EXISTS historial_casos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                enfermedad_id INTEGER NOT NULL,
                fecha TEXT NOT NULL CHECK(fecha LIKE '____-__-__'),
                casos INTEGER DEFAULT 0,
                recuperados INTEGER DEFAULT 0,
                fallecidos INTEGER DEFAULT 0,
                FOREIGN KEY (enfermedad_id) REFERENCES enfermedades(id),
                UNIQUE(enfermedad_id, fecha)
            );
            CREATE TABLE IF NOT EXISTS historial_consultas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fecha TEXT NOT NULL,
                enfermedad TEXT NOT NULL,
                casos INTEGER DEFAULT 0,
                estado TEXT DEFAULT 'Online'
            );
            CREATE TABLE IF NOT EXISTS campanas_salud (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                departamento TEXT NOT NULL,
                enfermedad TEXT NOT NULL,
                poblacion_objetivo INTEGER DEFAULT 0,
                estado TEXT DEFAULT 'Activa'
            );
            CREATE TABLE IF NOT EXISTS log_auditoria (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tabla TEXT NOT NULL,
                operacion TEXT NOT NULL,
                registro_id INTEGER,
                detalle TEXT,
                fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE INDEX IF NOT EXISTS idx_historial_fecha ON historial_casos(fecha);
            CREATE INDEX IF NOT EXISTS idx_historial_enfermedad ON historial_casos(enfermedad_id);
        """)
        conn.commit()
        conn.close()


class AdaptadorSqliteEnfermedades(_BaseSqlite, PuertoEnfermedades):
    def __init__(self, ruta_bd: str):
        super().__init__(ruta_bd)

    def guardar_datos(self, enfermedad: str, resumen: ResumenEnfermedad, historial: List[RegistroHistorico]) -> None:
        conn = self._conectar()
        cursor = conn.cursor()
        cursor.execute("INSERT OR IGNORE INTO enfermedades (nombre) VALUES (?)", (enfermedad,))
        cursor.execute("SELECT id FROM enfermedades WHERE nombre = ?", (enfermedad,))
        enf_id = cursor.fetchone()[0]
        cursor.execute("""
            INSERT OR REPLACE INTO resumen_enfermedades
            (enfermedad_id, total_casos, total_recuperados, total_fallecidos, total_activos)
            VALUES (?, ?, ?, ?, ?)
        """, (enf_id, resumen.casos, resumen.recuperados, resumen.fallecidos, resumen.activos))
        for reg in historial:
            cursor.execute("""
                INSERT OR REPLACE INTO historial_casos
                (enfermedad_id, fecha, casos, recuperados, fallecidos)
                VALUES (?, ?, ?, ?, ?)
            """, (enf_id, reg.fecha, reg.casos, reg.recuperados, reg.fallecidos))
        conn.commit()
        conn.close()

    def cargar_datos(self, enfermedad: str) -> Tuple[Optional[ResumenEnfermedad], List[RegistroHistorico]]:
        conn = self._conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM enfermedades WHERE nombre = ?", (enfermedad,))
        enf = cursor.fetchone()
        if not enf:
            conn.close()
            raise DatosNoEncontradosError(f"No hay datos locales para {enfermedad}")
        enf_id = enf[0]
        cursor.execute("SELECT * FROM resumen_enfermedades WHERE enfermedad_id = ?", (enf_id,))
        row = cursor.fetchone()
        if not row:
            conn.close()
            raise DatosNoEncontradosError(f"No hay resumen para {enfermedad}")
        resumen = ResumenEnfermedad(
            enfermedad=enfermedad,
            casos=row["total_casos"],
            recuperados=row["total_recuperados"],
            fallecidos=row["total_fallecidos"],
            activos=row["total_activos"]
        )
        cursor.execute("""
            SELECT fecha, casos, recuperados, fallecidos
            FROM historial_casos WHERE enfermedad_id = ?
            ORDER BY fecha ASC
        """, (enf_id,))
        historial = [
            RegistroHistorico(
                fecha=row["fecha"],
                casos=row["casos"],
                recuperados=row["recuperados"],
                fallecidos=row["fallecidos"]
            )
            for row in cursor.fetchall()
        ]
        conn.close()
        return resumen, historial