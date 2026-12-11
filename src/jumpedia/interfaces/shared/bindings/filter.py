from jumpedia.domain.value_objects.filter import FilterT
from jumpedia.interfaces.shared import dsls
from jumpedia.interfaces.shared.bindings import dsl


def filter(s: str | None) -> FilterT | None:
    return (
        None
        if s is None
        else dsls.filter.engine.FilterEngine().eval(dsl.build_dsl_input(s))
    )
