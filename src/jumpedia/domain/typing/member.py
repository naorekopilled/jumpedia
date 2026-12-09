import typing as t

lazy from jumpedia.domain.entities.member import MemberEntity
lazy from jumpedia.domain.typing.common import ID

MemberID = t.NewType("MemberID", ID)

ActorMemberEntity = t.NewType("ActorMemberEntity", MemberEntity)
