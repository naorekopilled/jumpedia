from dataclasses import dataclass

from jumpedia.shared.domain.enums.rank import MetaRank
from jumpedia.shared.domain.typing.user import UserID
from jumpedia.shared.domain.value_objects.user import UserNameStr


@dataclass(frozen=True, slots=True)
class UserInsert:
    id: UserID
    name: UserNameStr
    meta_rank: MetaRank
