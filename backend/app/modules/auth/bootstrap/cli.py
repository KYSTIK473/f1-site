"""Create or rotate the configured administrator using the migration account."""

import os

from dishka import make_container

from app.db import EngineProvider

from .handler import BootstrapHandler
from .provider import BootstrapProvider


def main():
    username = os.environ["ADMIN_USERNAME"].strip()
    password = os.environ["ADMIN_PASSWORD"]
    with make_container(EngineProvider(), BootstrapProvider()) as container, container() as scope:
        try:
            scope.get(BootstrapHandler)(username, password)
        except ValueError as exc:
            raise SystemExit(str(exc)) from exc
