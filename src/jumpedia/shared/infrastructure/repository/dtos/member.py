from dataclasses import dataclass

from jumpedia.shared.domain.enums.rank import CommunityRank
from jumpedia.shared.domain.typing.community import CommunityID
from jumpedia.shared.domain.typing.list import ListID
from jumpedia.shared.domain.typing.user import UserID


@dataclass(frozen=True, slots=True)
class MemberInsert:
    user_id: UserID
    community_id: CommunityID
    community_rank: CommunityRank
    selected_list_id: ListID | None
