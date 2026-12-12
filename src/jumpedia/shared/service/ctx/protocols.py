import typing as t

from jumpedia.shared.domain.entities.community import CommunityEntity
from jumpedia.shared.domain.entities.list import ListEntity
from jumpedia.shared.domain.entities.member import MemberEntity
from jumpedia.shared.domain.entities.user import UserEntity
from jumpedia.shared.domain.enums.rank import ServerRank
from jumpedia.shared.domain.sentinels.default import CTX_DEFAULT
from jumpedia.shared.domain.typing.member import ActorMemberEntity
from jumpedia.shared.domain.typing.server import ServerID
from jumpedia.shared.domain.typing.user import ActorUserEntity
from jumpedia.shared.service.ctx.containers import (
    UserCommunity,
    UserCommunityMember,
    UserCommunityMemberList,
)
from jumpedia.shared.service.ctx.types import (
    GenericCommunityLookupT,
    GenericListLookupT,
    GenericUserLookupT,
)


@t.runtime_checkable
class ServerContextT(t.Protocol):
    def server_id(self) -> ServerID: ...

    def server_rank(self) -> ServerRank: ...


class UserServiceContextT[
    UserLookupT,
](t.Protocol):
    @t.overload
    def user(
        self,
        user_lookup: CTX_DEFAULT,
        *,
        optional: t.Literal[True],
    ) -> ActorUserEntity | None: ...

    @t.overload
    def user(
        self,
        user_lookup: CTX_DEFAULT,
        *,
        optional: t.Literal[False] = False,
    ) -> ActorUserEntity: ...

    @t.overload
    def user(
        self,
        user_lookup: GenericUserLookupT[UserLookupT],
        *,
        optional: t.Literal[True],
    ) -> ActorUserEntity | UserEntity | None: ...

    @t.overload
    def user(
        self,
        user_lookup: GenericUserLookupT[UserLookupT],
        *,
        optional: t.Literal[False] = False,
    ) -> UserEntity: ...


class CommunityServiceContextT[
    CommunityNameT,
](t.Protocol):
    @t.overload
    def community(
        self,
        community_lookup: GenericCommunityLookupT[CommunityNameT],
        *,
        optional: t.Literal[False] = False,
    ) -> CommunityEntity: ...

    @t.overload
    def community(
        self,
        community_lookup: GenericCommunityLookupT[CommunityNameT],
        *,
        optional: t.Literal[True],
    ) -> CommunityEntity | None: ...


class MemberServiceContextT(t.Protocol):
    @t.overload
    def member(
        self,
        user: ActorUserEntity,
        community: CommunityEntity,
        *,
        optional: t.Literal[False] = False,
    ) -> ActorMemberEntity: ...

    @t.overload
    def member(
        self,
        user: ActorUserEntity,
        community: CommunityEntity,
        *,
        optional: t.Literal[True],
    ) -> ActorMemberEntity | None: ...

    @t.overload
    def member(
        self,
        user: UserEntity,
        community: CommunityEntity,
        *,
        optional: t.Literal[False] = False,
    ) -> MemberEntity: ...

    @t.overload
    def member(
        self,
        user: UserEntity,
        community: CommunityEntity,
        *,
        optional: t.Literal[True],
    ) -> MemberEntity | None: ...


class ListServiceContextT[
    ListNameT,
](t.Protocol):
    @t.overload
    def list(
        self,
        community: CommunityEntity,
        member: MemberEntity,
        list_lookup: GenericListLookupT[ListNameT],
        *,
        optional: t.Literal[False] = False,
    ) -> ListEntity: ...

    @t.overload
    def list(
        self,
        community: CommunityEntity,
        member: MemberEntity,
        list_lookup: GenericListLookupT[ListNameT],
        *,
        optional: t.Literal[True],
    ) -> ListEntity | None: ...


class UserCommunityServiceContextT[
    UserLookupT,
    CommunityNameT,
](t.Protocol):
    @t.overload
    def user_community(
        self,
        user_lookup: CTX_DEFAULT,
        community_lookup: GenericCommunityLookupT[CommunityNameT],
    ) -> UserCommunity[ActorUserEntity]: ...

    @t.overload
    def user_community(
        self,
        user_lookup: GenericUserLookupT[UserLookupT],
        community_lookup: GenericCommunityLookupT[CommunityNameT],
    ) -> UserCommunity[UserEntity]: ...


class UserCommunityMemberServiceContextT[
    UserLookupT,
    CommunityNameT,
](t.Protocol):
    @t.overload
    def user_community_member(
        self,
        user_lookup: CTX_DEFAULT,
        community_lookup: GenericCommunityLookupT[CommunityNameT],
    ) -> UserCommunityMember[ActorUserEntity, ActorMemberEntity]: ...

    @t.overload
    def user_community_member(
        self,
        user_lookup: GenericUserLookupT[UserLookupT],
        community_lookup: GenericCommunityLookupT[CommunityNameT],
    ) -> UserCommunityMember[UserEntity, MemberEntity]: ...


class UserCommunityMemberListServiceContextT[
    UserLookupT,
    CommunityNameT,
    ListNameT,
](t.Protocol):
    @t.overload
    def user_community_member_list(
        self,
        user_lookup: CTX_DEFAULT,
        community_lookup: GenericCommunityLookupT[CommunityNameT],
        list_lookup: GenericListLookupT[ListNameT],
    ) -> UserCommunityMemberList[ActorUserEntity, ActorMemberEntity]: ...

    @t.overload
    def user_community_member_list(
        self,
        user_lookup: GenericUserLookupT[UserLookupT],
        community_lookup: GenericCommunityLookupT[CommunityNameT],
        list_lookup: GenericListLookupT[ListNameT],
    ) -> UserCommunityMemberList[UserEntity, MemberEntity]: ...


class GenericServiceContextT[
    UserLookupT,
    CommunityNameT,
    ListNameT,
](
    UserServiceContextT[UserLookupT],
    CommunityServiceContextT[CommunityNameT],
    MemberServiceContextT,
    ListServiceContextT[ListNameT],
    UserCommunityServiceContextT[UserLookupT, CommunityNameT],
    UserCommunityMemberServiceContextT[UserLookupT, CommunityNameT],
    UserCommunityMemberListServiceContextT[
        UserLookupT,
        CommunityNameT,
        ListNameT,
    ],
    t.Protocol,
): ...


class GenericServerServiceContextT[
    UserLookupT,
    CommunityNameT,
    ListNameT,
](
    ServerContextT,
    GenericServiceContextT[UserLookupT, CommunityNameT, ListNameT],
    t.Protocol,
):
    pass
