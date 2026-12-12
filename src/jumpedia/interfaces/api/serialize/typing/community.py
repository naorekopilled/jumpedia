import datetime as dt
import typing as t


class CommunityDictT(t.TypedDict):
    community_id: int
    name: str
    default_selected_list_id: int | None
    created_at: dt.datetime
    limits: CommunityLimitsDictT


class CommunityLimitsDictT(t.TypedDict):
    community_list_count_max: int
    list_attribute_count_max: int
    list_task_count_max: int
    attribute_alias_count_max: int
    field_slot_count_max: int
    collection_entry_count_max: int
    collection_entry_alias_count_max: int


