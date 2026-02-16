import sqlite3
import os

class Database:

    def __init__(self, db_name: str = "biblioteca.db") -> None:
        self.db_name = db_name
        # Se creará la BD si no existe [cite: 47]
        if not os.path.exists(self.db_name):
            self.inicializar_tablas()

    def conectar(self):
        return sqlite3.connect(self.db_name)

    def inicializar_tablas(self) -> None:
        # Crea las tablas y realiza la carga inicial de datos
        sql_script = """
        CREATE TABLE IF NOT EXISTS libros (
            id                INTEGER PRIMARY KEY AUTOINCREMENT,
            isbn              TEXT    NOT NULL UNIQUE CHECK(length(isbn) = 10),
            titulo            TEXT    NOT NULL,
            anio              INTEGER NOT NULL CHECK(anio BETWEEN 1500 AND 2026),
            fecha_adquisicion DATE    NOT NULL,
            prestado          INTEGER NOT NULL DEFAULT 0 CHECK(prestado IN (0, 1)),
            numero_usuario    INTEGER,
            fecha_prestamo    DATE
        );
        """
        # Ponemos los INSERT para la carga inicial
        with self.conectar() as conn:
            cursor = conn.cursor()
            cursor.execute(sql_script)
            # Verificamos si está vacía antes de insertar para evitar duplicados
            cursor.execute("SELECT COUNT(*) FROM libros")
            if cursor.fetchone()[0] == 0:
                inserts = [
                    # ('0306406152', 'El Quijote De La Mancha', 1605, '2023-03-15', 0, None, None),
                    # ('0140157514', 'Cien Años De Soledad', 1967, '2023-05-20', 1, 1001, '2026-02-10'),
                    # ('0143034901', 'La Sombra Del Viento', 2001, '2023-07-10', 0, None, None),
                    # ('0451524934', '1984', 1949, '2022-11-01', 1, 1002, '2025-12-01'),
                    # ('0156012197', 'El Principito', 1943, '2024-01-20', 0, None, None),
                    # ('0394752848', 'Rayuela', 1963, '2023-09-05', 1, 1003, '2025-11-15'),
                    # ('0553273914', 'La Casa De Los Espiritus', 1982, '2024-06-12', 0, None, None),
                    # ('0802130305', 'Ficciones', 1944, '2024-03-28', 1, 1004, '2026-02-05')
                ]
                cursor.executemany("""
                    INSERT INTO libros (isbn, titulo, anio, fecha_adquisicion, prestado, numero_usuario, fecha_prestamo)
                    VALUES (?, ?, ?, ?, ?, ?, ?)""", inserts)
                conn.commit()