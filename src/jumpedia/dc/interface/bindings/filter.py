from jumpedia.shared.domain.value_objects.filter import FilterT
from jumpedia.shared.interface import dsls
from jumpedia.dc.interface.bindings import dsl


def filter(s: str | None) -> FilterT | None:
    return (
        None
        if s is None
        else dsls.filter.engine.FilterEngine().eval(dsl.build_dsl_input(s))
    )
