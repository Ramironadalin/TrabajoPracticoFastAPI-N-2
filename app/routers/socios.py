from fastapi import APIRouter, Depends, Response, status

from ..dependencies import get_prestamo_service, get_socio_service
from ..models import PrestamoRead, SocioCreate, SocioRead, SocioUpdate
from ..services.prestamos import PrestamoService
from ..services.socios import SocioService

router = APIRouter(prefix="/socios", tags=["socios"])


@router.post("", response_model=SocioRead, status_code=status.HTTP_201_CREATED)
def crear_socio(datos: SocioCreate, service: SocioService = Depends(get_socio_service)):
    return service.crear_socio(datos)


@router.get("", response_model=list[SocioRead])
def listar_socios(service: SocioService = Depends(get_socio_service)):
    return service.listar_socios()


@router.get("/{socio_id}", response_model=SocioRead)
def obtener_socio(socio_id: int, service: SocioService = Depends(get_socio_service)):
    return service.obtener_socio(socio_id)


@router.patch("/{socio_id}", response_model=SocioRead)
def actualizar_socio(
    socio_id: int, datos: SocioUpdate, service: SocioService = Depends(get_socio_service)
):
    return service.actualizar_socio(socio_id, datos)


@router.delete("/{socio_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_socio(socio_id: int, service: SocioService = Depends(get_socio_service)):
    service.eliminar_socio(socio_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{socio_id}/prestamos", response_model=list[PrestamoRead])
def prestamos_del_socio(
    socio_id: int,
    activos: bool = False,
    service: PrestamoService = Depends(get_prestamo_service),
):
    return service.listar_prestamos_socio(socio_id, activos)
