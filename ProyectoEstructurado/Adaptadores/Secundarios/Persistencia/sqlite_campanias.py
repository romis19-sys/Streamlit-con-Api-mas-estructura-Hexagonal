from typing import List
from Dominio.entidades import Campania
from Dominio.puertos import PuertoCampanias


class _BaseSqlite:
    def __init__(self, ruta_bd: str):
        self._ruta_bd = ruta_bd

    def _conectar(self):
        import sqlite3
        conn = sqlite3.connect(self._ruta_bd)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn


class AdaptadorSqliteCampanias(_BaseSqlite, PuertoCampanias):
    def __init__(self, ruta_bd: str):
        super().__init__(ruta_bd)

    def listar_campanas(self) -> List[Campania]:
        conn = self._conectar()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT nombre, departamento, enfermedad, poblacion_objetivo, estado
            FROM campanas_salud ORDER BY id DESC
        """)
        campanas = [
            Campania(
                nombre=row["nombre"],
                departamento=row["departamento"],
                enfermedad=row["enfermedad"],
                poblacion_objetivo=row["poblacion_objetivo"],
                estado=row["estado"]
            )
            for row in cursor.fetchall()
        ]
        conn.close()
        return campanas

    def registrar_campana(self, campania: Campania) -> None:
        conn = self._conectar()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO campanas_salud (nombre, departamento, enfermedad, poblacion_objetivo, estado)
            VALUES (?, ?, ?, ?, ?)
        """, (campania.nombre, campania.departamento, campania.enfermedad,
              campania.poblacion_objetivo, campania.estado))
        conn.commit()
        conn.close()

    def eliminar_campana(self, nombre: str) -> None:
        conn = self._conectar()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM campanas_salud WHERE nombre = ?", (nombre,))
        conn.commit()
        conn.close()