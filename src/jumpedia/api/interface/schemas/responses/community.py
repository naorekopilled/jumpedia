import datetime as dt
import typing as t

from jumpedia.api.interface.serialize.typing import assertions
from jumpedia.shared.domain.value_objects.community import CommunityLimits
lazy from jumpedia.shared.domain.entities.community import CommunityEntity


class CommunityEntityDictT(t.TypedDict):
    community_id: int
    name: str
    default_selected_list_id: int | None
    created_at: dt.datetime
    limits: CommunityLimitsDictT


assertions.assert_entity_fields_match_except_key(
    CommunityEntity,
    CommunityEntityDictT,
)


class CommunityLimitsDictT(t.TypedDict):
    community_list_count_max: int
    list_attribute_count_max: int
    list_task_count_max: int
    attribute_alias_count_max: int
    field_slot_count_max: int
    collection_entry_count_max: int
    collection_entry_alias_count_max: int


assertions.assert_fields_match(
    CommunityLimits,
    CommunityLimitsDictT,
    predicate=lambda name, anno: name.islower() and anno is int,
)
