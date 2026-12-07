from dataclasses import dataclass

lazy from jumpedia.domain.entities.member import MemberEntity
from jumpedia.domain.entities.user import UserEntity


@dataclass(frozen=True, slots=True)
class OptionalMemberWrapper:
    _data: tuple[None, None] | tuple[UserEntity, None] | tuple[UserEntity, MemberEntity]

    @property
    def user(self) -> UserEntity | None:
        return self._data[0]

    @property
    def member(self) -> MemberEntity | None:
        return self._data[1]

    def __str__(self) -> str:
        return (
            "<Unknown>"
            if self.user is None
            else f"{self.user.name} ({self.user.user_id})"
        )
