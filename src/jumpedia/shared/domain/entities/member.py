from dataclasses import dataclass

from jumpedia.shared.domain.entities.base import BaseEntity
from jumpedia.shared.domain.typing.member import MemberID
from jumpedia.shared.domain.typing.user import UserID
lazy from jumpedia.shared.domain.enums.rank import CommunityRank
lazy from jumpedia.shared.domain.typing.community import CommunityID
lazy from jumpedia.shared.domain.typing.list import ListID


@dataclass(frozen=True, slots=True)
class MemberEntity(BaseEntity[MemberID]):
    user_id: UserID
    community_id: CommunityID
    community_rank: CommunityRank = CommunityRank.DEFAULT
    selected_list_id: ListID | None = None

    @property
    def member_id(self) -> MemberID:
        return self.key[0]
