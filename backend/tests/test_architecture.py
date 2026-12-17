"""Keep each operation independently importable and explicitly mounted in FastAPI."""

import ast
from collections import Counter
from collections.abc import Iterator
from importlib import import_module
from importlib.util import resolve_name
from inspect import unwrap
from pathlib import Path

import pytest
from dishka import Scope
from fastapi import Request
from fastapi.routing import APIRoute
from sqlalchemy.orm import Session

from app.modules.imports.database import ImportSession
from app.modules.imports.load_package.handler import LoadPackageHandler
from app.modules.imports.resolve_conflict.handler import ResolveConflictHandler
from app.unit_of_work import UnitOfWorkDecorator

BACKEND = Path(__file__).resolve().parents[1]
APP = BACKEND / "app"
MODULES = APP / "modules"


def module_name(path: Path) -> str:
    name = ".".join(path.relative_to(BACKEND).with_suffix("").parts)
    return name.removesuffix(".__init__")


def imported_modules(path: Path) -> Iterator[str]:
    package = module_name(path.parent)
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"), filename=str(path))):
        if isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = resolve_name("." * node.level + (node.module or ""), package)
            yield base
            # "from . import other_operation" imports a child of the named package.
            yield from (f"{base}.{alias.name}" for alias in node.names)


def operation_of(module: str, operations: set[str]) -> str | None:
    while module:
        if module in operations:
            return module
        module = module.rpartition(".")[0]
    return None


def test_operations_only_depend_on_their_own_code_and_shared_modules():
    operations = {
        module_name(path.parent)
        for path in MODULES.rglob("*.py")
        if path.name in {"controller.py", "handler.py", "cli.py"}
    }
    # HTTP routers and the domain-level CLI launchers connect the operations.
    composition = {module_name(path) for path in MODULES.glob("*/router.py")}
    composition.update(module_name(path) for path in MODULES.glob("*/__main__.py"))
    composition.update(module_name(path) for path in MODULES.glob("*/providers.py"))
    composition.update({"app.main", "app.container", "app.show_query"})

    violations = set()
    for path in APP.rglob("*.py"):
        source = module_name(path)
        if source in composition:
            continue
        owner = operation_of(source, operations)
        for target in imported_modules(path):
            dependency = operation_of(target, operations)
            if target in composition or (dependency and dependency != owner):
                violations.add(f"{source} -> {target}")

    assert not violations, sorted(violations)


def test_each_http_operation_is_registered_explicitly_and_once():
    from app.main import app

    controllers = set()
    main_imports = set(imported_modules(APP / "main.py"))
    for domain in MODULES.iterdir():
        domain_controllers = {module_name(path) for path in domain.rglob("controller.py")}
        if not domain_controllers:
            continue
        router = domain / "router.py"
        assert module_name(router) in main_imports
        assert domain_controllers <= set(imported_modules(router))

        providers = set(imported_modules(domain / "providers.py"))
        for controller in domain.rglob("controller.py"):
            provider = controller.with_name("provider.py")
            assert provider.is_file() and module_name(provider) in providers, provider
        controllers.update(domain_controllers)

    registered = {}
    for route in app.routes:
        if isinstance(route, APIRoute):
            for method in route.methods:
                key = (method, route.path_format)
                assert key not in registered, f"Duplicate route {key}"
                registered[key] = unwrap(route.endpoint).__module__
    assert controllers
    assert Counter(registered.values()) == Counter(controllers)


def call_name(node: ast.expr) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    return ""


@pytest.fixture
def request_scope():
    from app.container import build_container

    request = Request({"type": "http", "method": "GET"})
    with build_container() as root, root({Request: request}, scope=Scope.REQUEST) as scope:
        yield scope


def test_http_controllers_delegate_to_injected_handlers(request_scope):
    for path in MODULES.rglob("controller.py"):
        imports = set(imported_modules(path))
        assert not any(
            name.split(".")[0] in {"sqlalchemy", "psycopg"}
            or name.startswith(("app.db", "app.tables"))
            or "repository" in name.split(".")
            for name in imports
        ), f"{path} imports persistence code"

        tree = ast.parse(path.read_text(), filename=str(path))
        endpoints = [
            fn
            for fn in tree.body
            if isinstance(fn, ast.FunctionDef)
            and any(
                isinstance(d, ast.Call)
                and isinstance(d.func, ast.Attribute)
                and d.func.attr in {"get", "post", "patch", "put", "delete", "api_route"}
                for d in fn.decorator_list
            )
        ]
        assert len(endpoints) == 1, path
        endpoint = endpoints[0]
        assert "inject_sync" in {call_name(d) for d in endpoint.decorator_list}, path
        injected = [
            arg
            for arg in (*endpoint.args.args, *endpoint.args.kwonlyargs)
            if isinstance(arg.annotation, ast.Subscript)
            and call_name(arg.annotation.value) == "FromDishka"
        ]
        assert len(injected) == 1, f"{path} should inject its operation handler"
        argument = injected[0]
        handler_type = call_name(argument.annotation.slice)
        handler_module = f"{module_name(path.parent)}.handler"
        assert f"{handler_module}.{handler_type}" in imports, path
        handler_class = getattr(import_module(handler_module), handler_type)
        handler = request_scope.get(handler_class)
        if handler_class is LoadPackageHandler:
            # The journal must survive a failed import and the import a failed refresh.
            for step in (
                handler.create_batch,
                handler.apply_package,
                handler.mark_batch,
                handler.refresh_careers,
            ):
                assert isinstance(step, UnitOfWorkDecorator), path
                assert step.session is request_scope.get(ImportSession), path
        elif any(
            isinstance(d, ast.Call) and call_name(d.func) in {"post", "put", "patch", "delete"}
            for d in endpoint.decorator_list
        ):
            assert isinstance(handler, UnitOfWorkDecorator), path
            session = ImportSession if handler_class is ResolveConflictHandler else Session
            assert handler.session is request_scope.get(session), path
            handler = handler.decorated
        assert isinstance(handler, handler_class), path

        calls = [call_name(node.func) for node in ast.walk(endpoint) if isinstance(node, ast.Call)]
        assert calls.count(argument.arg) == 1, f"{path} must call its injected handler"
        assert handler_type not in calls, f"{path} constructs its own handler"
        forbidden = {
            "execute",
            "scalars",
            "scalar",
            "exec_driver_sql",
            "commit",
            "rollback",
            "flush",
        }
        assert not forbidden.intersection(calls), f"{path} performs persistence in HTTP"


def test_transaction_control_is_outside_handlers_and_repositories():
    for path in MODULES.rglob("*.py"):
        if path.name == "provider.py":
            continue
        assert "app.unit_of_work" not in set(imported_modules(path)), path
        tree = ast.parse(path.read_text(), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                assert call_name(node.func) not in {"commit", "rollback", "begin", "begin_nested"}, path


def test_application_queries_use_sqlalchemy_expressions():
    for path in APP.rglob("*.py"):
        tree = ast.parse(path.read_text(), filename=str(path))
        imports = set(imported_modules(path))
        raw_sql = {"text", "literal_column", "exec_driver_sql"}
        assert not any(
            module.startswith("sqlalchemy.") and module.rpartition(".")[2] in raw_sql
            for module in imports
        ), f"{path} imports a raw SQL interface"
        calls = {call_name(node.func) for node in ast.walk(tree) if isinstance(node, ast.Call)}
        assert not raw_sql.intersection(calls), f"{path} executes SQL supplied as a string"
        sql_paths = [
            node.value
            for node in ast.walk(tree)
            if isinstance(node, ast.Constant)
            and isinstance(node.value, str)
            and node.value.endswith(".sql")
        ]
        assert not (sql_paths and calls.intersection({"read_text", "read_bytes", "open"})), (
            f"{path} loads SQL from disk"
        )
