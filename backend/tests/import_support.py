"""Use the production command providers with the test fixture's database connection."""

from contextlib import contextmanager

from dishka import Provider, Scope, from_context, make_container

from app.modules.imports.database import ImportSession
from app.modules.imports.load_package.handler import LoadPackageHandler
from app.modules.imports.load_package.provider import LoadPackageProvider
from app.modules.imports.resolve_conflict.handler import ResolveConflictHandler
from app.modules.imports.resolve_conflict.provider import ResolveConflictProvider


class BoundSessionProvider(Provider):
    session = from_context(ImportSession, scope=Scope.REQUEST)


@contextmanager
def import_scope(bind):
    with (
        ImportSession(bind, join_transaction_mode="create_savepoint") as session,
        make_container(
            BoundSessionProvider(), LoadPackageProvider(), ResolveConflictProvider()
        ) as root,
        root({ImportSession: session}) as scope,
    ):
        yield scope


def load_file(bind, path):
    with import_scope(bind) as scope:
        return scope.get(LoadPackageHandler)(path)


def resolve(parent_session, conflict_id, decision, actor):
    with import_scope(parent_session.connection()) as scope:
        return scope.get(ResolveConflictHandler)(conflict_id, decision, actor)
