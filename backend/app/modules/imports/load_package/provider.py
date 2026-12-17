from dishka import Provider, Scope, provide

from app.unit_of_work import UnitOfWorkDecorator

from ..database import ImportSession
from .handler import ApplyPackageHandler, LoadPackageHandler
from .repository import LoadPackageRepository


class LoadPackageProvider(Provider):
    scope = Scope.REQUEST
    repository = provide(LoadPackageRepository)

    @provide
    def handler(self, repository: LoadPackageRepository, session: ImportSession) -> LoadPackageHandler:
        # A failed load must leave a journal entry. A failed refresh must keep the loaded package.
        return LoadPackageHandler(
            create_batch=UnitOfWorkDecorator(repository.create_batch, session),
            apply_package=UnitOfWorkDecorator(ApplyPackageHandler(repository), session),
            mark_batch=UnitOfWorkDecorator(repository.mark_batch, session),
            refresh_careers=UnitOfWorkDecorator(repository.refresh_careers, session),
            get_batch=repository.batch,
        )
