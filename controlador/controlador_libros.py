import csv
import sqlite3
from datetime import datetime, date
from modelo.database import Database
from modelo.libro import Libro


class ControladorLibros:
    def __init__(self) -> None:
        self.db = Database()

    def buscar_items(self, titulo: str = "", anio: int = None, disponible: bool = None) -> list[Libro]:
        query = "SELECT * FROM libros WHERE 1=1"
        params = []
        if titulo:
            query += " AND titulo LIKE ?"
            params.append(f"%{titulo}%")
        if anio:
            query += " AND anio = ?"
            params.append(anio)
        if disponible is not None:
            query += " AND prestado = ?"
            params.append(1 if not disponible else 0)

        libros_encontrados = []
        with self.db.conectar() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            for row in cursor.fetchall():
                f_adq = datetime.strptime(row[4], '%Y-%m-%d').date()
                f_pres = datetime.strptime(row[7], '%Y-%m-%d').date() if row[7] else None

                libro = Libro(
                    isbn_10=row[1], titulo=row[2], anio=row[3],
                    fecha_adquisicion=f_adq, prestado=bool(row[5]),
                    numero_usuario=row[6], fecha_prestamo=f_pres
                )
                libros_encontrados.append(libro)
        return libros_encontrados

    def crear_libro(self, isbn: str, titulo: str, anio: int, fecha_adq: str) -> bool:
        try:
            # Validamos el objeto antes de insertar para comprobar si saltan los errores de ISBN o Año
            Libro(isbn_10=isbn, titulo=titulo, anio=int(anio), fecha_adquisicion=date.today())

            with self.db.conectar() as conn:
                conn.execute("""INSERT INTO libros (isbn, titulo, anio, fecha_adquisicion) 
                             VALUES (?, ?, ?, ?)""", (isbn, titulo, anio, fecha_adq))
                conn.commit()
            return True
        except Exception as e:
            print(f"Error al crear: {e}")
            return False

    def eliminar_libro(self, isbn: str) -> bool:
        try:
            with self.db.conectar() as conn:
                conn.execute("DELETE FROM libros WHERE isbn = ?", (isbn,))
                conn.commit()
            return True
        except Exception:
            return False

    def editar_libro(self, isbn_original: str, nuevo_titulo: str, nuevo_anio: int) -> bool:
        try:
            with self.db.conectar() as conn:
                conn.execute("UPDATE libros SET titulo = ?, anio = ? WHERE isbn = ?",
                             (nuevo_titulo, nuevo_anio, isbn_original))
                conn.commit()
            return True
        except Exception:
            return False

    def prestar_libro(self, isbn: str, num_usuario: int, fecha_manual: str = None) -> bool:
        try:
            # Si no nos pasan fecha, usamos hoy. Si nos la pasan (para pruebas), usamos esa.
            fecha_final = fecha_manual if fecha_manual else date.today().strftime('%Y-%m-%d')

            with self.db.conectar() as conn:
                cursor = conn.cursor()
                # Controlamos que esté disponible
                cursor.execute("SELECT prestado FROM libros WHERE isbn=?", (isbn,))
                resultado = cursor.fetchone()
                if not resultado or resultado[0] == 1:
                    return False

                # Actualizamos
                cursor.execute("""
                    UPDATE libros 
                    SET prestado = 1, numero_usuario = ?, fecha_prestamo = ? 
                    WHERE isbn = ?
                """, (num_usuario, fecha_final, isbn))
                conn.commit()
            return True
        except Exception as e:
            print(f"Error en préstamo: {e}")
            return False

    def devolver_libro(self, isbn: str) -> bool:
        # Devolvemos el libro para que vuelva a estar disponible
        try:
            with self.db.conectar() as conn:
                conn.execute("""
                    UPDATE libros 
                    SET prestado = 0, numero_usuario = NULL, fecha_prestamo = NULL 
                    WHERE isbn = ?
                """, (isbn,))
                conn.commit()
            return True
        except Exception:
            return False

    def exportar_vencidos(self) -> str:
        # Exportamos a CSV libros con plazo cumplido
        vencidos = [l for l in self.buscar_items() if l.ha_pasado_tiempo_maximo()]
        if not vencidos: return "No hay libros con plazo cumplido."

        nombre = "libros_vencidos.csv"
        with open(nombre, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["ISBN", "Título", "Usuario", "Fecha"])
            for l in vencidos:
                writer.writerow([l.isbn_10, l.titulo, l.numero_usuario, l.fecha_prestamo])
        return f"Exportado a {nombre}"