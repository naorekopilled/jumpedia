import typing as t


class classproperty[TOwner, TValue]:
    # Pyright requires value callable. So use TOwner instead type[TOwner] for now
    def __init__(self, func: t.Callable[[TOwner], TValue]) -> None:
        self.fget: t.Callable[[type[TOwner]], TValue] = func  # type: ignore

    def __get__(self, instance: TOwner | None, owner: type[TOwner]) -> TValue:
        return self.fget(owner)


_UNCACHED = sentinel("_UNCACHED")

class cached_classproperty[TOwner, TValue](classproperty[TOwner, TValue]):
    def __init__(self, func: t.Callable[[TOwner], TValue]) -> None:
        super().__init__(func)
        self._value: TValue | _UNCACHED = _UNCACHED

    def __get__(self, instance: TOwner | None, owner: type[TOwner]) -> TValue:
        if self._value is _UNCACHED:
            self._value = self.fget(owner)

        return self._value
