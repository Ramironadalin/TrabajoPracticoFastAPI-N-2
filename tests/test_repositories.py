"""Tests unitarios de los repositories (sin pasar por HTTP)."""
from datetime import date

import pytest
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from app.exceptions import ErrorIntegridad
from app.models import Autor, Libro, Prestamo, Socio
from app.repositories import (
    AutorRepository,
    LibroRepository,
    PrestamoRepository,
    SocioRepository,
)


@pytest.fixture
def session():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as s:
        yield s


def test_guardar_obtener_listar_y_eliminar(session):
    repo = AutorRepository(session)
    autor = Autor(nombre="Cortázar")
    repo.guardar(autor)
    assert autor.id is not None
    assert repo.obtener(autor.id).nombre == "Cortázar"
    assert repo.obtener(999) is None
    assert [a.nombre for a in repo.listar()] == ["Cortázar"]
    repo.eliminar(autor)
    assert repo.listar() == []


def test_guardar_duplicado_lanza_error_integridad_y_hace_rollback(session):
    repo = SocioRepository(session)
    repo.guardar(Socio(nombre="Ana", email="ana@mail.com"))
    with pytest.raises(ErrorIntegridad):
        repo.guardar(Socio(nombre="Otra", email="ana@mail.com"))
    # la sesión quedó usable después del rollback
    assert len(repo.listar()) == 1


def test_libros_filtra_por_disponibilidad_y_autores(session):
    repo = LibroRepository(session)
    con_stock = Libro(titulo="A", isbn="1", stock=2)
    agotado = Libro(titulo="B", isbn="2", stock=0)
    repo.guardar(con_stock, agotado)
    assert [l.isbn for l in repo.listar()] == ["1", "2"]
    assert [l.isbn for l in repo.listar(disponibles=True)] == ["1"]
    assert [l.isbn for l in repo.listar(disponibles=False)] == ["2"]

    autor = Autor(nombre="X")
    AutorRepository(session).guardar(autor)
    assert not repo.tiene_autor(con_stock, autor)
    repo.agregar_autor(con_stock, autor)
    assert repo.tiene_autor(con_stock, autor)


def test_prestamos_consultas(session):
    socio = Socio(nombre="Ana", email="ana@mail.com")
    libro = Libro(titulo="A", isbn="1", stock=3)
    repo = PrestamoRepository(session)
    repo.guardar(socio, libro)
    activo = Prestamo(
        socio_id=socio.id, libro_id=libro.id,
        fecha_prestamo=date(2026, 1, 1), fecha_vencimiento=date(2026, 1, 15),
    )
    devuelto = Prestamo(
        socio_id=socio.id, libro_id=libro.id,
        fecha_prestamo=date(2026, 1, 1), fecha_vencimiento=date(2026, 1, 15),
        fecha_devolucion=date(2026, 1, 10),
    )
    repo.guardar(activo, devuelto)

    assert len(repo.listar()) == 2
    assert [p.id for p in repo.listar(activos=True)] == [activo.id]
    assert len(repo.listar_por_socio(socio.id)) == 2
    assert [p.id for p in repo.listar_por_socio(socio.id, activos=True)] == [activo.id]
    assert repo.existe_para_libro(libro.id) and not repo.existe_para_libro(999)
    assert repo.existe_para_socio(socio.id) and not repo.existe_para_socio(999)
