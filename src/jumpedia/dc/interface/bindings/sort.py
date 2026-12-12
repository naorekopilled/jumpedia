from jumpedia.shared.domain.value_objects.attribute import AttributeSynStr
from jumpedia.shared.interface import dsls
from jumpedia.dc.interface.bindings import dsl


def sorts(s: str | None) -> tuple[tuple[AttributeSynStr, bool], ...]:
    return (
        ()
        if s is None
        else tuple(
            (AttributeSynStr(sort), asc)
            for sort, asc in dsls.sort.engine.SortEngine().eval(
                dsl.build_dsl_input(s)
            )
        )
    )
