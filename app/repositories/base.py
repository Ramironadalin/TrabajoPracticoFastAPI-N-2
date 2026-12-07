"""Repositorio base: único lugar (junto con los demás repositorios) que toca la Session."""
from typing import Generic, TypeVar

from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, SQLModel, select

from ..exceptions import ErrorIntegridad

T = TypeVar("T", bound=SQLModel)


class BaseRepository(Generic[T]):
    modelo: type[T]

    def __init__(self, session: Session):
        self.session = session

    def obtener(self, id: int) -> T | None:
        """Devuelve la entidad o None si no existe (decidir qué hacer es cosa del service)."""
        return self.session.get(self.modelo, id)

    def listar(self) -> list[T]:
        return list(self.session.exec(select(self.modelo).order_by(self.modelo.id)).all())

    def guardar(self, *entidades: SQLModel) -> None:
        """Persiste una o varias entidades en una sola transacción.

        Si la base rechaza algo por unicidad se hace rollback y se lanza
        ErrorIntegridad, para que el service no dependa de SQLAlchemy.
        """
        self.session.add_all(entidades)
        try:
            self.session.commit()
        except IntegrityError as exc:
            self.session.rollback()
            raise ErrorIntegridad() from exc
        for entidad in entidades:
            self.session.refresh(entidad)

    def eliminar(self, entidad: T) -> None:
        self.session.delete(entidad)
        self.session.commit()
