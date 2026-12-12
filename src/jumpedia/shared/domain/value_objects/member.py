from dataclasses import dataclass

from jumpedia.shared.domain.entities.user import UserEntity
from jumpedia.shared.domain.errors.internal import ProgrammingError
lazy from jumpedia.shared.domain.entities.member import MemberEntity


# "Public" services should always prefer returning SameUserAndMember instead of just
# MemberEntity because otherwise no user information besides the user_id is available.
# Internally, only return SameUserAndMember if the user is not passed into the method
# itself, so every information is available.
@dataclass(frozen=True, slots=True)
class SameUserAndMember:
    user: UserEntity
    member: MemberEntity

    def __post_init__(self) -> None:
        if self.user.user_id != self.member.user_id:
            raise ProgrammingError(
                "User and member are not the same person, because they don't share the same user_id"
            )
