"""Failures that callers of an application operation can handle."""


class OperationError(Exception):
    pass


class NotFound(OperationError):
    pass


class Conflict(OperationError):
    pass


class InvalidInput(OperationError):
    pass


class AccessDenied(OperationError):
    pass


class AuthenticationRequired(OperationError):
    pass
