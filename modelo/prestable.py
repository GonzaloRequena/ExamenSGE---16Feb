from abc import ABC
from datetime import date


class Prestable(ABC):

    # Atributo de clase con el valor máximo de días (31 días por defecto)
    DIAS_MAXIMOS = 31

    def __init__(self, prestado: bool = False, numero_usuario: int = None,
                 fecha_prestamo: date = None, **kwargs) -> None:
        # Constructor cooperativo
        super().__init__(**kwargs)
        self.prestado = prestado
        self.numero_usuario = numero_usuario
        self.fecha_prestamo = fecha_prestamo

    def ha_pasado_tiempo_maximo(self) -> bool:
        """
        Calcula automáticamente si se ha superado el tiempo máximo de préstamo
        Usa la diferencia entre la fecha actual y la del préstamo
        """

        # Si no está prestado o no hay fecha, no puede haber pasado el tiempo máximo
        if not self.prestado or self.fecha_prestamo is None:
            return False

        # Obtener la fecha de hoy
        hoy = date.today()

        # Calcular la diferencia absoluta en días
        dias_transcurridos = abs((hoy - self.fecha_prestamo).days)

        # Comparar con el atributo de clase
        return dias_transcurridos > self.DIAS_MAXIMOS