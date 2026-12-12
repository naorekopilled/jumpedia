from dataclasses import dataclass

from jumpedia.shared.domain.entities.base import BaseEntity
from jumpedia.shared.domain.typing.user import UserID


@dataclass(frozen=True, slots=True)
class ApiKeyEntity(BaseEntity[UserID]):
    key_hash: bytes

    @property
    def user_id(self) -> UserID:
        return self.key[0]
