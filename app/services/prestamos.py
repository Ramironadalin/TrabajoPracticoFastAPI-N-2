"""Lógica de negocio de préstamos y devoluciones."""
from datetime import date, timedelta

from ..exceptions import Conflicto, NoEncontrado, Prohibido
from ..models import Prestamo
from ..repositories import PrestamoRepository
from .libros import LibroService
from .socios import SocioService

MAX_PRESTAMOS_ACTIVOS = 3
PLAZO_DIAS = 14
MULTA_POR_DIA = 100


def calcular_multa(fecha_vencimiento: date, fecha_devolucion: date) -> int:
    dias_atraso = max(0, (fecha_devolucion - fecha_vencimiento).days)
    return MULTA_POR_DIA * dias_atraso


class PrestamoService:
    def __init__(
        self,
        prestamos: PrestamoRepository,
        socios: SocioService,
        libros: LibroService,
    ):
        self.prestamos = prestamos
        self.socios = socios
        self.libros = libros

    def obtener_prestamo(self, prestamo_id: int) -> Prestamo:
        prestamo = self.prestamos.obtener(prestamo_id)
        if prestamo is None:
            raise NoEncontrado(f"Prestamo {prestamo_id} no existe")
        return prestamo

    def listar_prestamos(self, activos: bool = False) -> list[Prestamo]:
        return self.prestamos.listar(activos)

    def listar_prestamos_socio(self, socio_id: int, activos: bool = False) -> list[Prestamo]:
        self.socios.obtener_socio(socio_id)  # 404 si no existe
        return self.prestamos.listar_por_socio(socio_id, activos)

    def crear_prestamo(self, socio_id: int, libro_id: int, hoy: date) -> Prestamo:
        socio = self.socios.obtener_socio(socio_id)  # regla 7
        libro = self.libros.obtener_libro(libro_id)  # regla 7

        if not socio.activo:  # regla 3
            raise Prohibido("El socio está inactivo")
        activos = self.prestamos.listar_por_socio(socio_id, activos=True)
        if len(activos) >= MAX_PRESTAMOS_ACTIVOS:  # regla 1
            raise Conflicto(f"El socio ya tiene {MAX_PRESTAMOS_ACTIVOS} préstamos activos")
        if libro.stock <= 0:  # regla 2
            raise Conflicto("No hay stock del libro")

        libro.stock -= 1
        prestamo = Prestamo(
            socio_id=socio_id,
            libro_id=libro_id,
            fecha_prestamo=hoy,
            fecha_vencimiento=hoy + timedelta(days=PLAZO_DIAS),  # regla 4
        )
        self.prestamos.guardar(prestamo, libro)  # una sola transacción
        return prestamo

    def devolver_prestamo(self, prestamo_id: int, hoy: date) -> Prestamo:
        prestamo = self.obtener_prestamo(prestamo_id)  # regla 7
        if prestamo.fecha_devolucion is not None:  # regla 6
            raise Conflicto("El préstamo ya fue devuelto")

        libro = self.libros.obtener_libro(prestamo.libro_id)
        prestamo.fecha_devolucion = hoy
        prestamo.multa = calcular_multa(prestamo.fecha_vencimiento, hoy)  # regla 5
        libro.stock += 1  # regla 5
        self.prestamos.guardar(prestamo, libro)  # una sola transacción
        return prestamo
