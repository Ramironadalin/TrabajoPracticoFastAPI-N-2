"""Dependencias inyectables: fecha actual, repositories y services."""
from datetime import date

from fastapi import Depends
from sqlmodel import Session

from .database import get_session
from .repositories import (
    AutorRepository,
    LibroRepository,
    PrestamoRepository,
    SocioRepository,
)
from .services.autores import AutorService
from .services.libros import LibroService
from .services.prestamos import PrestamoService
from .services.socios import SocioService


def get_hoy() -> date:
    """Fecha actual. Es una dependencia para poder fijarla en los tests."""
    return date.today()


# --- Repositories (única capa que recibe la Session) ---

def get_autor_repository(session: Session = Depends(get_session)) -> AutorRepository:
    return AutorRepository(session)


def get_libro_repository(session: Session = Depends(get_session)) -> LibroRepository:
    return LibroRepository(session)


def get_socio_repository(session: Session = Depends(get_session)) -> SocioRepository:
    return SocioRepository(session)


def get_prestamo_repository(session: Session = Depends(get_session)) -> PrestamoRepository:
    return PrestamoRepository(session)


# --- Services (reciben repositories / otros services, nunca la Session) ---

def get_autor_service(repo: AutorRepository = Depends(get_autor_repository)) -> AutorService:
    return AutorService(repo)


def get_socio_service(
    socios: SocioRepository = Depends(get_socio_repository),
    prestamos: PrestamoRepository = Depends(get_prestamo_repository),
) -> SocioService:
    return SocioService(socios, prestamos)


def get_libro_service(
    libros: LibroRepository = Depends(get_libro_repository),
    prestamos: PrestamoRepository = Depends(get_prestamo_repository),
    autores: AutorService = Depends(get_autor_service),
) -> LibroService:
    return LibroService(libros, prestamos, autores)


def get_prestamo_service(
    prestamos: PrestamoRepository = Depends(get_prestamo_repository),
    socios: SocioService = Depends(get_socio_service),
    libros: LibroService = Depends(get_libro_service),
) -> PrestamoService:
    return PrestamoService(prestamos, socios, libros)
