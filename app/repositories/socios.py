from ..models import Socio
from .base import BaseRepository


class SocioRepository(BaseRepository[Socio]):
    modelo = Socio
