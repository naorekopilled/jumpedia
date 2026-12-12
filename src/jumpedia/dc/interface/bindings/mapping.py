from jumpedia.shared.domain.typing.collection_entry import AbstractCollectionT
from jumpedia.shared.domain.typing.field_mapping import RawFieldMappingT
from jumpedia.shared.domain.value_objects.attribute import AttributeSynStr
from jumpedia.shared.domain.value_objects.field_slot import FieldSlotStr
from jumpedia.shared.interface import dsls
from jumpedia.dc.interface.bindings import dsl


def collection(s: str | None) -> AbstractCollectionT:
    return (
        ()
        if s is None
        else tuple(
            (
                FieldSlotStr(k),
                tuple(FieldSlotStr(elem) for elem in v),
            )
            for k, v in dsls.mapping.engine.MappingEngine().eval(
                dsl.build_dsl_input(s)
            )
        )
    )


def field_mapping(
    s: str | None,
) -> RawFieldMappingT:
    return tuple(
        ()
        if s is None
        else tuple(
            (AttributeSynStr(k), tuple(FieldSlotStr(slot) for slot in v))
            for k, v in dsls.mapping.engine.MappingEngine().eval(
                dsl.build_dsl_input(s)
            )
        )
    )
