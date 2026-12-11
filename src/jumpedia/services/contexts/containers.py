import typing as t

from jumpedia.domain.entities.community import CommunityEntity
from jumpedia.domain.entities.list import ListEntity
from jumpedia.domain.entities.member import MemberEntity
from jumpedia.domain.entities.user import UserEntity


class UserCommunity[
    UserT: UserEntity = UserEntity,
](t.NamedTuple):
    user: UserT
    community: CommunityEntity


class UserCommunityMember[
    UserT: UserEntity = UserEntity,
    MemberT: MemberEntity = MemberEntity,
](t.NamedTuple):
    user: UserT
    community: CommunityEntity
    member: MemberT


class UserCommunityMemberList[
    UserT: UserEntity = UserEntity,
    MemberT: MemberEntity = MemberEntity,
](t.NamedTuple):
    user: UserT
    community: CommunityEntity
    member: MemberT
    list: ListEntity
