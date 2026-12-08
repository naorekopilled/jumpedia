import typing as t

from jumpedia.domain.entities.community import CommunityEntity
from jumpedia.domain.entities.list import ListEntity
from jumpedia.domain.entities.member import MemberEntity
from jumpedia.domain.entities.user import UserEntity
from jumpedia.domain.typing.user import UserID
from jumpedia.domain.value_objects.user import UserNameStr


class UserAndMember(t.NamedTuple):
    user: UserEntity
    member: MemberEntity


class UserCommunityMember(t.NamedTuple):
    user: UserEntity
    community: CommunityEntity
    member: MemberEntity


class UserCommunityMemberList(t.NamedTuple):
    user: UserEntity
    community: CommunityEntity
    member: MemberEntity
    list: ListEntity
