from dishka import Provider, Scope, provide
from sqlalchemy.orm import Session

from app.unit_of_work import UnitOfWorkDecorator

from .handler import RefreshCareersHandler
from .repository import CareerRefreshRepository


class RefreshCareersProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(CareerRefreshRepository)

    @provide(provides=RefreshCareersHandler)
    def handler(self, repository: CareerRefreshRepository, session: Session) -> UnitOfWorkDecorator:
        return UnitOfWorkDecorator(RefreshCareersHandler(repository), session)
