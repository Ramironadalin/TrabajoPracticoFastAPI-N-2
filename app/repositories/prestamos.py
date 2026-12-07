from sqlmodel import select

from ..models import Prestamo
from .base import BaseRepository


class PrestamoRepository(BaseRepository[Prestamo]):
    modelo = Prestamo

    def listar(self, activos: bool = False) -> list[Prestamo]:
        consulta = select(Prestamo).order_by(Prestamo.id)
        if activos:
            consulta = consulta.where(Prestamo.fecha_devolucion == None)  # noqa: E711
        return list(self.session.exec(consulta).all())

    def listar_por_socio(self, socio_id: int, activos: bool = False) -> list[Prestamo]:
        consulta = select(Prestamo).where(Prestamo.socio_id == socio_id).order_by(Prestamo.id)
        if activos:
            consulta = consulta.where(Prestamo.fecha_devolucion == None)  # noqa: E711
        return list(self.session.exec(consulta).all())

    def existe_para_libro(self, libro_id: int) -> bool:
        consulta = select(Prestamo.id).where(Prestamo.libro_id == libro_id)
        return self.session.exec(consulta).first() is not None

    def existe_para_socio(self, socio_id: int) -> bool:
        consulta = select(Prestamo.id).where(Prestamo.socio_id == socio_id)
        return self.session.exec(consulta).first() is not None
