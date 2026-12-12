from dataclasses import dataclass

from jumpedia.shared.domain.entities.base import BaseEntity
from jumpedia.shared.domain.enums.rank import MetaRank
from jumpedia.shared.domain.typing.user import UserID
lazy from jumpedia.shared.domain.value_objects.user import UserNameStr


@dataclass(frozen=True, slots=True)
class UserEntity(BaseEntity[UserID]):
    name: UserNameStr
    meta_rank: MetaRank = MetaRank.DEFAULT

    @property
    def user_id(self) -> UserID:
        return self.key[0]
