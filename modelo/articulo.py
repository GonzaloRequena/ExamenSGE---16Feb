from abc import ABC, abstractmethod
from utilidades.utilidades import formatear_linea  #
from datetime import date


class Articulo(ABC):
    def __init__(self, titulo: str, anio: int, fecha_adquisicion: date, **kwargs) -> None:
        super().__init__(**kwargs)  # Constructor cooperativo
        self.titulo = formatear_linea(titulo)
        self.anio = self._validar_anio(anio)
        self.fecha_adquisicion = fecha_adquisicion

    def _validar_anio(self, anio: int) -> int:
        anio_actual = date.today().year
        if 1500 <= anio <= anio_actual:
            return anio
        raise ValueError(f"El año debe estar entre 1500 y {anio_actual}")

    @abstractmethod
    def mostrar_detalle(self) -> str:
        pass
