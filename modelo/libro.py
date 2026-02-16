from .articulo import Articulo
from .prestable import Prestable
from datetime import date


class Libro(Articulo, Prestable):

    def __init__(self, isbn_10: str, titulo: str, anio: int,
                 fecha_adquisicion: date, **kwargs) -> None:

        # Validación del ISBN-10 antes de inicializar
        if not self._validar_isbn_10(isbn_10):
            raise ValueError("El ISBN-10 no cumple la validación matemática ")

        self.isbn_10 = isbn_10

        # Llamada al constructor cooperativo
        super().__init__(
            titulo=titulo,
            anio=anio,
            fecha_adquisicion=fecha_adquisicion,
            **kwargs
        )

    def _validar_isbn_10(self, isbn: str) -> bool:
        # Limpiar el string de posibles guiones
        digits = [int(d) for d in isbn if d.isdigit()]

        if len(digits) != 10:
            return False

        # Multiplicar dígitos por 10, 9, 8, 7, 6, 5, 4, 3, 2, 1
        suma = sum(d * (10 - i) for i, d in enumerate(digits))

        # Debe ser múltiplo de 11
        return suma % 11 == 0

    # def _validar_isbn_10(self, isbn: str) -> bool:
    #     digits = [int(d) for d in isbn if d.isdigit()]
    #     if len(digits) != 10:
    #         return False
    #     return True

    def mostrar_detalle(self) -> str:
        estado = "Prestado" if self.prestado else "Disponible"
        return f"LIBRO: {self.titulo} | ISBN: {self.isbn_10} | Estado: {estado}"
