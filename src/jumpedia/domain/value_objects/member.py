from dataclasses import dataclass

lazy from jumpedia.domain.entities.member import MemberEntity
from jumpedia.domain.entities.user import UserEntity


@dataclass(frozen=True, slots=True)
class OptionalUserMemberWrapper:
    _data: None | tuple[UserEntity, MemberEntity]

    @property
    def user(self) -> UserEntity | None:
        return None if self._data is None else self._data[0]

    @property
    def member(self) -> MemberEntity | None:
        return None if self._data is None else self._data[1]

    def __str__(self) -> str:
        return (
            "<Unknown>"
            if self.user is None
            else f"{self.user.name} ({self.user.user_id})"
        )
