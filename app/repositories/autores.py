from ..models import Autor
from .base import BaseRepository


class AutorRepository(BaseRepository[Autor]):
    modelo = Autor
