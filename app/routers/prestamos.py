from datetime import date

from fastapi import APIRouter, Depends, status

from ..dependencies import get_hoy, get_prestamo_service
from ..models import PrestamoCreate, PrestamoRead
from ..services.prestamos import PrestamoService

router = APIRouter(prefix="/prestamos", tags=["prestamos"])


@router.post("", response_model=PrestamoRead, status_code=status.HTTP_201_CREATED)
def registrar_prestamo(
    datos: PrestamoCreate,
    service: PrestamoService = Depends(get_prestamo_service),
    hoy: date = Depends(get_hoy),
):
    return service.crear_prestamo(datos.socio_id, datos.libro_id, hoy)


@router.get("", response_model=list[PrestamoRead])
def listar_prestamos(activos: bool = False, service: PrestamoService = Depends(get_prestamo_service)):
    return service.listar_prestamos(activos)


@router.get("/{prestamo_id}", response_model=PrestamoRead)
def obtener_prestamo(prestamo_id: int, service: PrestamoService = Depends(get_prestamo_service)):
    return service.obtener_prestamo(prestamo_id)


@router.post("/{prestamo_id}/devolucion", response_model=PrestamoRead)
def registrar_devolucion(
    prestamo_id: int,
    service: PrestamoService = Depends(get_prestamo_service),
    hoy: date = Depends(get_hoy),
):
    return service.devolver_prestamo(prestamo_id, hoy)
