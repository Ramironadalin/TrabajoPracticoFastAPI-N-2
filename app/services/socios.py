"""Lógica de negocio de socios."""
from ..exceptions import Conflicto, ErrorIntegridad, NoEncontrado
from ..models import Socio, SocioCreate, SocioUpdate
from ..repositories import PrestamoRepository, SocioRepository

MSG_EMAIL = "Ya existe un socio con ese email"


class SocioService:
    def __init__(self, socios: SocioRepository, prestamos: PrestamoRepository):
        self.socios = socios
        self.prestamos = prestamos

    def _guardar(self, socio: Socio) -> Socio:
        try:
            self.socios.guardar(socio)
        except ErrorIntegridad:
            raise Conflicto(MSG_EMAIL)
        return socio

    def obtener_socio(self, socio_id: int) -> Socio:
        socio = self.socios.obtener(socio_id)
        if socio is None:
            raise NoEncontrado(f"Socio {socio_id} no existe")
        return socio

    def crear_socio(self, datos: SocioCreate) -> Socio:
        return self._guardar(Socio.model_validate(datos))

    def listar_socios(self) -> list[Socio]:
        return self.socios.listar()

    def actualizar_socio(self, socio_id: int, datos: SocioUpdate) -> Socio:
        socio = self.obtener_socio(socio_id)
        socio.sqlmodel_update(datos.model_dump(exclude_unset=True))
        return self._guardar(socio)

    def eliminar_socio(self, socio_id: int) -> None:
        socio = self.obtener_socio(socio_id)
        if self.prestamos.existe_para_socio(socio_id):
            raise Conflicto(f"Socio {socio_id} tiene préstamos asociados")
        self.socios.eliminar(socio)
