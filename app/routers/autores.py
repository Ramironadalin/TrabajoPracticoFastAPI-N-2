from fastapi import APIRouter, Depends, Response, status

from ..dependencies import get_autor_service
from ..models import AutorCreate, AutorRead, AutorUpdate
from ..services.autores import AutorService

router = APIRouter(prefix="/autores", tags=["autores"])


@router.post("", response_model=AutorRead, status_code=status.HTTP_201_CREATED)
def crear_autor(datos: AutorCreate, service: AutorService = Depends(get_autor_service)):
    return service.crear_autor(datos)


@router.get("", response_model=list[AutorRead])
def listar_autores(service: AutorService = Depends(get_autor_service)):
    return service.listar_autores()


@router.get("/{autor_id}", response_model=AutorRead)
def obtener_autor(autor_id: int, service: AutorService = Depends(get_autor_service)):
    return service.obtener_autor(autor_id)


@router.patch("/{autor_id}", response_model=AutorRead)
def actualizar_autor(
    autor_id: int, datos: AutorUpdate, service: AutorService = Depends(get_autor_service)
):
    return service.actualizar_autor(autor_id, datos)


@router.delete("/{autor_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_autor(autor_id: int, service: AutorService = Depends(get_autor_service)):
    service.eliminar_autor(autor_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
