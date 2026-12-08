import typing as t

from jumpedia.domain.entities.community import CommunityEntity
from jumpedia.domain.entities.list import ListEntity
from jumpedia.domain.entities.member import MemberEntity
from jumpedia.domain.entities.user import UserEntity
from jumpedia.domain.enums.rank import ServerRank
from jumpedia.domain.sentinels.default import CTX_DEFAULT
from jumpedia.domain.typing.server import ServerID
from jumpedia.domain.typing.user import UserID
from jumpedia.domain.value_objects.community import CommunityNameStr
from jumpedia.domain.value_objects.list import ListNameStr
from jumpedia.domain.value_objects.user import UserNameStr
from jumpedia.services.contexts.containers import (
    UserCommunityMember,
    UserCommunityMemberList,
)


class UserCreationDataT(t.Protocol):
    @property
    def user_id(self) -> UserID: ...

    @property
    def name(self) -> UserNameStr: ...


if t.TYPE_CHECKING:
    from ty_extensions import Intersection

    lazy from jumpedia.services.contexts.api import (
        ApiCommunityNameT,
        ApiListNameT,
        ApiServiceContext,
        ApiUserLookupT,
    )
    lazy from jumpedia.services.contexts.discord import (
        DiscordCommunityNameT,
        DiscordListNameT,
        DiscordServiceContext,
        DiscordUserLookupT,
    )

    type GenericUserLookupT[T = t.Never] = (
        Intersection[DiscordUserLookupT, ApiUserLookupT] | T
    )
    type GenericCommunityNameT[T = t.Never] = (
        Intersection[DiscordCommunityNameT, ApiCommunityNameT] | T
    )
    type GenericListNameT[T = t.Never] = (
        Intersection[DiscordListNameT, ApiListNameT] | T
    )
else:
    type GenericUserLookupT = t.Any
    type GenericCommunityNameT = t.Any
    type GenericListNameT = t.Any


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
        user_lookup: GenericUserLookupT[UserLookupT],
        *,
        optional: t.Literal[True],
    ) -> UserEntity | None: ...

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
        community_name: GenericCommunityNameT[CommunityNameT],
        *,
        optional: t.Literal[False] = False,
    ) -> CommunityEntity: ...

    @t.overload
    def community(
        self,
        community_name: GenericCommunityNameT[CommunityNameT],
        *,
        optional: t.Literal[True],
    ) -> CommunityEntity | None: ...


class MemberServiceContextT[
    UserLookupT,
](t.Protocol):
    @t.overload
    def member(
        self,
        user_lookup: GenericUserLookupT[UserLookupT],
        community: CommunityEntity,
        *,
        optional: t.Literal[False] = False,
    ) -> MemberEntity: ...

    @t.overload
    def member(
        self,
        user_lookup: GenericUserLookupT[UserLookupT],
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
        list_name: GenericListNameT[ListNameT],
        *,
        optional: t.Literal[False] = False,
    ) -> ListEntity: ...

    @t.overload
    def list(
        self,
        community: CommunityEntity,
        member: MemberEntity,
        list_name: GenericListNameT[ListNameT],
        *,
        optional: t.Literal[True],
    ) -> ListEntity | None: ...


class UserCommunityMemberServiceContextT[
    UserLookupT,
    CommunityNameT,
](t.Protocol):
    def user_community_member(
        self,
        user_lookup: GenericUserLookupT[UserLookupT],
        community_name: GenericCommunityNameT[CommunityNameT],
    ) -> UserCommunityMember: ...


class UserCommunityMemberListServiceContextT[
    UserLookupT,
    CommunityNameT,
    ListNameT,
](t.Protocol):
    def user_community_member_list(
        self,
        user_lookup: GenericUserLookupT[UserLookupT] | UserLookupT,
        community_name: GenericCommunityNameT[CommunityNameT],
        list_name: GenericListNameT[ListNameT],
    ) -> UserCommunityMemberList: ...


class GenericServiceContextT[
    UserLookupT,
    CommunityNameT,
    ListNameT,
](
    UserServiceContextT[UserLookupT],
    CommunityServiceContextT[CommunityNameT],
    MemberServiceContextT[UserLookupT],
    ListServiceContextT[ListNameT],
    UserCommunityMemberServiceContextT[UserLookupT, CommunityNameT],
    UserCommunityMemberListServiceContextT[
        UserLookupT,
        CommunityNameT,
        ListNameT,
    ],
    t.Protocol,
): ...


class GenericServerServiceContextT[
    UserLookupT = GenericUserLookupT,
    CommunityNameT = GenericCommunityNameT,
    ListNameT = GenericListNameT,
](
    ServerContextT,
    GenericServiceContextT[UserLookupT, CommunityNameT, ListNameT],
    t.Protocol,
):
    pass


type AnyServiceContextT = DiscordServiceContext | ApiServiceContext

# ---------------------------------------------------------------------------
# Assignment checks (pyright only, never called)
# ---------------------------------------------------------------------------


def _type_check_api(ctx: ApiServiceContext) -> None:
    _: GenericServiceContextT[
        GenericUserLookupT[UserID],
        CommunityNameStr,
        ListNameStr,
    ] = ctx


def _type_check_discord(ctx: DiscordServiceContext) -> None:
    _: GenericServerServiceContextT[
        t.Never,
        CTX_DEFAULT,
        CTX_DEFAULT,
    ] = ctx
