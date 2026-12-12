from dataclasses import dataclass

from jumpedia.shared.domain.entities.list import ListEntity
from jumpedia.shared.domain.entities.user import UserEntity
from jumpedia.shared.domain.enums.rank import CommunityRank, ServerRank
from jumpedia.shared.domain.sentinels.unknown import UNKNOWN
from jumpedia.shared.domain.typing.community import CommunityID
from jumpedia.shared.domain.typing.list import ListID
from jumpedia.shared.domain.typing.user import UserID
from jumpedia.shared.domain.value_objects.member import SameUserAndMember


@dataclass(frozen=True, slots=True)
class MemberCreationData:
    user_id: UserID
    community_id: CommunityID
    community_rank: CommunityRank = CommunityRank.DEFAULT
    selected_list_id: ListID | None = None


@dataclass(frozen=True, slots=True)
class UserAndMemberInfo:
    user: UserEntity
    server_rank: ServerRank | UNKNOWN
    member_info: MemberInfo | None


@dataclass(frozen=True, slots=True)
class MemberInfo:
    user_member: SameUserAndMember
    selected_list: ListEntity | None


@dataclass(frozen=True, slots=True)
class CommunityRankEdited:
    before: SameUserAndMember
    after: SameUserAndMember


@dataclass(frozen=True, slots=True)
class SelectedListEdited:
    before: SameUserAndMember
    after: SameUserAndMember
    list_after: ListEntity | None
