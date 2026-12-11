from dataclasses import dataclass

from jumpedia.domain.entities.community import CommunityEntity
from jumpedia.domain.entities.list import ListEntity
from jumpedia.domain.typing.community import CommunityID
from jumpedia.domain.value_objects.community import CommunityNameStr
from jumpedia.domain.value_objects.datetime import DateTimeWrapper
from jumpedia.domain.value_objects.member import SameUserAndMember


@dataclass(frozen=True, slots=True)
class CommunityInfo:
    community: CommunityEntity
    default_selected_list: ListEntity | None
    members: tuple[SameUserAndMember, ...]
    lists: tuple[ListEntity, ...]
    total_task_count: int


@dataclass(frozen=True, slots=True)
class CommunitySummary:
    name: CommunityNameStr
    created: DateTimeWrapper
    member_count: int
    list_count: int
    total_task_count: int


@dataclass(frozen=True, slots=True)
class PreparedDeleteCommunity:
    community_id: CommunityID
