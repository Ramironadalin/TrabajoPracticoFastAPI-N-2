"""Lógica de negocio de autores."""
from ..exceptions import NoEncontrado
from ..models import Autor, AutorCreate, AutorUpdate
from ..repositories import AutorRepository


class AutorService:
    def __init__(self, autores: AutorRepository):
        self.autores = autores

    def obtener_autor(self, autor_id: int) -> Autor:
        autor = self.autores.obtener(autor_id)
        if autor is None:
            raise NoEncontrado(f"Autor {autor_id} no existe")
        return autor

    def crear_autor(self, datos: AutorCreate) -> Autor:
        autor = Autor.model_validate(datos)
        self.autores.guardar(autor)
        return autor

    def listar_autores(self) -> list[Autor]:
        return self.autores.listar()

    def actualizar_autor(self, autor_id: int, datos: AutorUpdate) -> Autor:
        autor = self.obtener_autor(autor_id)
        autor.sqlmodel_update(datos.model_dump(exclude_unset=True))
        self.autores.guardar(autor)
        return autor

    def eliminar_autor(self, autor_id: int) -> None:
        autor = self.obtener_autor(autor_id)
        self.autores.eliminar(autor)  # SQLAlchemy limpia la tabla intermedia
