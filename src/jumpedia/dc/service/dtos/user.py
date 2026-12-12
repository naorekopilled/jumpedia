from jumpedia.shared.domain.entities.user import UserEntity
from jumpedia.shared.domain.enums.rank import MetaRank
from jumpedia.shared.domain.typing.user import UserID
from jumpedia.shared.domain.value_objects.attribute import dataclass
from jumpedia.shared.domain.value_objects.user import UserNameStr


@dataclass(frozen=True, slots=True)
class BasicUserData:
    user_id: UserID
    name: UserNameStr


@dataclass(frozen=True, slots=True)
class UserData(BasicUserData):
    meta_rank: MetaRank = MetaRank.DEFAULT


@dataclass(frozen=True, slots=True)
class MetaRankEdited:
    before: UserEntity
    after: UserEntity
