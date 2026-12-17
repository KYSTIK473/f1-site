import argparse
import json
from pathlib import Path

from dishka import make_container

from ..database import ImportDatabaseProvider
from .handler import LoadPackageHandler
from .provider import LoadPackageProvider


def main():
    parser = argparse.ArgumentParser(description="Import an F1 Stats JSON or JSON.GZ package.")
    parser.add_argument("package", type=Path)
    args = parser.parse_args()
    with make_container(ImportDatabaseProvider(), LoadPackageProvider()) as container, container() as scope:
        batch = scope.get(LoadPackageHandler)(args.package)
    print(json.dumps(batch, default=str, ensure_ascii=False, indent=2))
    return 0 if batch["state"] == "done" and not batch["error"] else 1
