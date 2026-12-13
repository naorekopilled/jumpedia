import annotationlib
import typing as t

from jumpedia.shared.utils.expr import expr
lazy from jumpedia.shared.domain.entities.base import BaseEntity


def assert_fields_match(
    base_type: t.TypeForm[t.Any],
    /,
    *matching_types: t.TypeForm[t.Any],
    predicate: t.Callable[[str, t.Any], bool] | None = None,
) -> None:
    if not matching_types:
        return

    if predicate is None:
        predicate = lambda *_: True

    field_names_of_types: tuple[tuple[t.TypeForm[t.Any], frozenset[str]], ...] = tuple(
        (typ, frozenset(annotationlib.get_annotations(typ))) for typ in matching_types
    )

    for field_name, annotation in annotationlib.get_annotations(base_type).items():
        if not predicate(field_name, annotation):
            continue

        for typ, field_names_of_type in field_names_of_types:
            if field_name not in field_names_of_type:
                raise TypeError(f"type {typ!r} has no field named {field_name!r}")


def assert_entity_fields_match_except_key(
    base_type: t.TypeForm[t.Any],
    /,
    *matching_types: t.TypeForm[t.Any],
    additional_predicate: t.Callable[[str, t.Any], bool] | None = None,
) -> None:
    predicate: t.Callable[[str, t.Any], bool] = lambda name, _: (
        name != expr(t"{BaseEntity.key}").partition(".")[2]
    )
    final_predicate: t.Callable[[str, t.Any], bool]

    if additional_predicate is None:
        final_predicate = predicate
    else:
        final_predicate = lambda name, anno: (
            predicate(name, anno) and additional_predicate(name, anno)
        )

    assert_fields_match(
        base_type,
        *matching_types,
        predicate=final_predicate,
    )
