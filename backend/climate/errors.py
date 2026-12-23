"""Errors shared by every provider. Their messages are shown to the user."""


class ClimateError(Exception):
    """Base error; `code` is a stable, machine-readable reason."""

    code = "error"

    def __init__(self, message: str, *, code: str | None = None) -> None:
        super().__init__(message)
        if code:
            self.code = code


class AuthError(ClimateError):
    """The account needs to sign in again."""

    code = "auth"


class ConnectionFailed(ClimateError):
    """The provider's servers could not be reached."""

    code = "connection"


class RateLimited(ClimateError):
    """The provider asked us to slow down."""

    code = "rate_limited"


class ProviderError(ClimateError):
    """The provider answered, but refused or returned something unexpected."""

    code = "provider"
