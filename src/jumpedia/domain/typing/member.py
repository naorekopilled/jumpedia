import typing as t
from dataclasses import dataclass

lazy from jumpedia.domain.entities.member import MemberEntity
lazy from jumpedia.domain.typing.common import ID
lazy from jumpedia.domain.typing.user import ActorUserEntity
lazy from jumpedia.domain.value_objects.member import SameUserAndMember

MemberID = t.NewType("MemberID", ID)

ActorMemberEntity = t.NewType("ActorMemberEntity", MemberEntity)


if t.TYPE_CHECKING:

    @dataclass(frozen=True, slots=True)
    class ActorUserAndMember(SameUserAndMember):
        user: ActorUserEntity
        member: ActorMemberEntity
else:
    ActorUserAndMember = SameUserAndMember
