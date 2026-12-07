from sqlmodel import select

from ..models import Autor, Libro
from .base import BaseRepository


class LibroRepository(BaseRepository[Libro]):
    modelo = Libro

    def listar(self, disponibles: bool | None = None) -> list[Libro]:
        consulta = select(Libro).order_by(Libro.id)
        if disponibles is True:
            consulta = consulta.where(Libro.stock > 0)
        elif disponibles is False:
            consulta = consulta.where(Libro.stock == 0)
        return list(self.session.exec(consulta).all())

    def tiene_autor(self, libro: Libro, autor: Autor) -> bool:
        return autor in libro.autores

    def agregar_autor(self, libro: Libro, autor: Autor) -> None:
        libro.autores.append(autor)
        self.guardar(libro)
