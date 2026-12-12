import typing as t
from dataclasses import dataclass

lazy from jumpedia.shared.domain.entities.member import MemberEntity
lazy from jumpedia.shared.domain.typing.common import ID
lazy from jumpedia.shared.domain.typing.user import ActorUserEntity
lazy from jumpedia.shared.domain.value_objects.member import SameUserAndMember

MemberID = t.NewType("MemberID", ID)

ActorMemberEntity = t.NewType("ActorMemberEntity", MemberEntity)


if t.TYPE_CHECKING:

    @dataclass(frozen=True, slots=True)
    class ActorUserAndMember(SameUserAndMember):
        user: ActorUserEntity
        member: ActorMemberEntity
else:
    ActorUserAndMember = SameUserAndMember
