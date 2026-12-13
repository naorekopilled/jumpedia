import typing as t

from jumpedia.shared.domain.typing.user import UserID


class CommunityCreateRequestT(t.TypedDict):
    community_name: str
    community_owner_id: UserID
    community_list_count_max: t.NotRequired[int]
    list_attribute_count_max: t.NotRequired[int]
    list_task_count_max: t.NotRequired[int]
    attribute_alias_count_max: t.NotRequired[int]
    field_slot_count_max: t.NotRequired[int]
    collection_entry_count_max: t.NotRequired[int]
    collection_entry_alias_count_max: t.NotRequired[int]


