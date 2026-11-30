"""Errors the services raise. app/main.py turns them into HTTP responses."""


class NotFoundError(LookupError):
    """Something asked for doesn't exist (-> 404)."""


class InvalidRequestError(ValueError):
    """The request makes no sense, e.g. an unknown location code (-> 422)."""
