"""Orchestrate the journal, atomic package application and post-import refresh."""

import logging
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy.exc import DBAPIError

from ..package import Package, read_package
from .loader import Loader
from .repository import LoadPackageRepository

log = logging.getLogger(__name__)


@dataclass
class ApplyPackageHandler:
    repository: LoadPackageRepository

    def __call__(self, batch_id: int, package: Package) -> None:
        loader = Loader(self.repository, package, batch_id)
        loader.apply()
        self.repository.finish_import()
        self.repository.mark_batch(
            batch_id,
            source=package.source,
            state="done",
            processed=loader.processed,
            conflicts=loader.conflicts,
        )


@dataclass
class LoadPackageHandler:
    create_batch: Callable[[str], int]
    apply_package: Callable[[int, Package], None]
    mark_batch: Callable[..., None]
    refresh_careers: Callable[[], None]
    get_batch: Callable[[int], dict]

    def __call__(self, path: Path) -> dict:
        batch_id = self.create_batch(path.name)
        source = "unknown"
        try:
            package = read_package(path)
            source = package.source
            self.apply_package(batch_id, package)
        except Exception as exc:
            # Keep PostgreSQL's diagnostic without connection credentials or bound data.
            message = (
                getattr(getattr(exc.orig, "diag", None), "message_primary", None)
                if isinstance(exc, DBAPIError)
                else str(exc)
            )
            self.mark_batch(
                batch_id,
                source=source,
                state="failed",
                error=(message or type(exc).__name__)[:2000],
            )
        else:
            try:
                self.refresh_careers()
            except DBAPIError:
                log.exception("Career refresh failed after batch %s", batch_id)
                self.mark_batch(
                    batch_id,
                    error="Пакет применён. Требуется повторное обновление карьерного отчёта.",
                )
        return self.get_batch(batch_id)
