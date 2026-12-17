from collections.abc import Callable
from typing import Generic, ParamSpec, TypeVar

from sqlalchemy.orm import Session

Params = ParamSpec("Params")
Result = TypeVar("Result")


class UnitOfWorkDecorator(Generic[Params, Result]):
    """Finish the command's transaction, including any work done by the auth dependency."""

    def __init__(self, decorated: Callable[Params, Result], session: Session):
        self.decorated = decorated
        self.session = session

    def __call__(self, *args: Params.args, **kwargs: Params.kwargs) -> Result:
        try:
            result = self.decorated(*args, **kwargs)
            self.session.commit()
            return result
        except BaseException:
            self.session.rollback()
            raise
