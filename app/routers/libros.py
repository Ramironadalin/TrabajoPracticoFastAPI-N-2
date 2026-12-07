from fastapi import APIRouter, Depends, Response, status

from ..dependencies import get_libro_service
from ..models import LibroCreate, LibroRead, LibroUpdate
from ..services.libros import LibroService

router = APIRouter(prefix="/libros", tags=["libros"])


@router.post("", response_model=LibroRead, status_code=status.HTTP_201_CREATED)
def crear_libro(datos: LibroCreate, service: LibroService = Depends(get_libro_service)):
    return LibroRead.model_validate(service.crear_libro(datos))


@router.get("", response_model=list[LibroRead])
def listar_libros(
    disponibles: bool | None = None, service: LibroService = Depends(get_libro_service)
):
    return [LibroRead.model_validate(l) for l in service.listar_libros(disponibles)]


@router.get("/{libro_id}", response_model=LibroRead)
def obtener_libro(libro_id: int, service: LibroService = Depends(get_libro_service)):
    return LibroRead.model_validate(service.obtener_libro(libro_id))


@router.patch("/{libro_id}", response_model=LibroRead)
def actualizar_libro(
    libro_id: int, datos: LibroUpdate, service: LibroService = Depends(get_libro_service)
):
    return LibroRead.model_validate(service.actualizar_libro(libro_id, datos))


@router.delete("/{libro_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_libro(libro_id: int, service: LibroService = Depends(get_libro_service)):
    service.eliminar_libro(libro_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{libro_id}/autores/{autor_id}", response_model=LibroRead)
def asociar_autor(
    libro_id: int, autor_id: int, service: LibroService = Depends(get_libro_service)
):
    return LibroRead.model_validate(service.asociar_autor(libro_id, autor_id))
