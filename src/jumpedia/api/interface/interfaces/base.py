import inspect
import typing as t

from fastapi import APIRouter

from jumpedia.shared.domain.errors.internal import ProgrammingError
from jumpedia.api.interface.ctx.http_method import HttpMethod


class BaseInterface:
    def __init_subclass__(cls, prefix: str, tags: list[str]) -> None:
        cls._prefix = prefix
        cls._tags = tags
        cls._instance: t.Self | None = None

    def __new__(cls) -> t.Self:
        if cls._instance is None:
            cls._instance = super().__new__(cls)

        return cls._instance

    def __init__(self) -> None:
        if hasattr(self, "router"):
            raise ProgrammingError("router already defined and not via base class")

        self.router = APIRouter(
            prefix=self.__class__._prefix,
            tags=self.__class__._tags,  # ty: ignore[invalid-argument-type]
        )

        for name, method in inspect.getmembers(
            type(self), predicate=inspect.isfunction
        ):
            route: tuple[str, HttpMethod, dict[str, t.Any]] | None = getattr(
                method, "__api_route__", None
            )

            if route is None:
                continue

            path, http_method, kwargs = route

            self.router.add_api_route(
                path,
                getattr(self, name),
                methods=[http_method.value],
                **kwargs,
            )
