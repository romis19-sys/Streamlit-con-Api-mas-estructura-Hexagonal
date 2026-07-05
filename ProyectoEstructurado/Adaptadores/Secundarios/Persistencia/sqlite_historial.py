from typing import List
from Dominio.entidades import ConsultaHistorial
from Dominio.puertos import PuertoHistorial


class _BaseSqlite:
    def __init__(self, ruta_bd: str):
        self._ruta_bd = ruta_bd

    def _conectar(self):
        import sqlite3
        conn = sqlite3.connect(self._ruta_bd)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn


class AdaptadorSqliteHistorial(_BaseSqlite, PuertoHistorial):
    def __init__(self, ruta_bd: str):
        super().__init__(ruta_bd)

    def guardar_consulta(self, consulta: ConsultaHistorial) -> None:
        conn = self._conectar()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO historial_consultas (fecha, enfermedad, casos, estado)
            VALUES (?, ?, ?, ?)
        """, (consulta.fecha, consulta.enfermedad, consulta.casos, consulta.estado))
        conn.commit()
        conn.close()

    def obtener_historial(self, limite: int = 10) -> List[ConsultaHistorial]:
        conn = self._conectar()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT fecha, enfermedad, casos, estado
            FROM historial_consultas
            ORDER BY id DESC LIMIT ?
        """, (limite,))
        resultados = [
            ConsultaHistorial(
                fecha=row["fecha"],
                enfermedad=row["enfermedad"],
                casos=row["casos"],
                estado=row["estado"]
            )
            for row in cursor.fetchall()
        ]
        conn.close()
        return resultados