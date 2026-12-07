"""Lógica de negocio de libros."""
from ..exceptions import Conflicto, ErrorIntegridad, NoEncontrado
from ..models import Libro, LibroCreate, LibroUpdate
from ..repositories import LibroRepository, PrestamoRepository
from .autores import AutorService

MSG_ISBN = "Ya existe un libro con ese ISBN"


class LibroService:
    def __init__(
        self,
        libros: LibroRepository,
        prestamos: PrestamoRepository,
        autores: AutorService,
    ):
        self.libros = libros
        self.prestamos = prestamos
        self.autores = autores

    def _guardar(self, libro: Libro) -> Libro:
        try:
            self.libros.guardar(libro)
        except ErrorIntegridad:
            raise Conflicto(MSG_ISBN)
        return libro

    def obtener_libro(self, libro_id: int) -> Libro:
        libro = self.libros.obtener(libro_id)
        if libro is None:
            raise NoEncontrado(f"Libro {libro_id} no existe")
        return libro

    def crear_libro(self, datos: LibroCreate) -> Libro:
        return self._guardar(Libro.model_validate(datos))

    def listar_libros(self, disponibles: bool | None = None) -> list[Libro]:
        return self.libros.listar(disponibles)

    def actualizar_libro(self, libro_id: int, datos: LibroUpdate) -> Libro:
        libro = self.obtener_libro(libro_id)
        libro.sqlmodel_update(datos.model_dump(exclude_unset=True))
        return self._guardar(libro)

    def eliminar_libro(self, libro_id: int) -> None:
        libro = self.obtener_libro(libro_id)
        if self.prestamos.existe_para_libro(libro_id):
            raise Conflicto(f"Libro {libro_id} tiene préstamos asociados")
        self.libros.eliminar(libro)  # SQLAlchemy limpia la tabla intermedia

    def asociar_autor(self, libro_id: int, autor_id: int) -> Libro:
        libro = self.obtener_libro(libro_id)
        autor = self.autores.obtener_autor(autor_id)
        if self.libros.tiene_autor(libro, autor):
            raise Conflicto("El autor ya está asociado al libro")
        self.libros.agregar_autor(libro, autor)
        return libro
