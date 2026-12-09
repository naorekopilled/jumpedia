from dataclasses import dataclass

from jumpedia.domain.entities.user import UserEntity
from jumpedia.domain.errors.internal import ProgrammingError
lazy from jumpedia.domain.entities.member import MemberEntity


@dataclass(frozen=True, slots=True)
class SameUserAndMember:
    user: UserEntity
    member: MemberEntity

    def __post_init__(self) -> None:
        if self.user.user_id != self.member.member_id:
            raise ProgrammingError(
                "User and member are not the same, because they don't share the same user_id"
            )
