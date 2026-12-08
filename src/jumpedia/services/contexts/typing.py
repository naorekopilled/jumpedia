import typing as t

from jumpedia.domain.entities.community import CommunityEntity
from jumpedia.domain.entities.list import ListEntity
from jumpedia.domain.entities.member import MemberEntity
from jumpedia.domain.entities.user import UserEntity
from jumpedia.domain.sentinels.default import CTX_DEFAULT
from jumpedia.domain.typing.user import UserID
from jumpedia.domain.value_objects.community import CommunityNameStr
from jumpedia.domain.value_objects.list import ListNameStr
from jumpedia.domain.value_objects.user import UserNameStr
from jumpedia.services.contexts.api import ApiServiceContext
from jumpedia.services.contexts.discord import DiscordServiceContext
from jumpedia.services.contexts.containers import UserCommunityMember, UserCommunityMemberList


class UserCreationDataT(t.Protocol):
    @property
    def user_id(self) -> UserID: ...

    @property
    def name(self) -> UserNameStr: ...


type DefaultUserLookupT = UserCreationDataT | CTX_DEFAULT
type DefaultCommunityNameT = CommunityNameStr
type DefaultListNameT = ListNameStr


class UserServiceContextT[
    UserLookupT = DefaultUserLookupT,
](t.Protocol):
    @t.overload
    def user(
        self,
        user_lookup: UserCreationDataT | CTX_DEFAULT | UserLookupT,
        *,
        optional: t.Literal[True],
    ) -> UserEntity | None: ...

    @t.overload
    def user(
        self,
        user_lookup: UserCreationDataT | CTX_DEFAULT | UserLookupT,
        *,
        optional: t.Literal[False] = False,
    ) -> UserEntity: ...


class CommunityServiceContextT[
    CommunityNameT = DefaultCommunityNameT,
](t.Protocol):
    @t.overload
    def community(
        self,
        community_name: CommunityNameStr | CommunityNameT,
        *,
        optional: t.Literal[False] = False,
    ) -> CommunityEntity: ...

    @t.overload
    def community(
        self,
        community_name: CommunityNameStr | CommunityNameT,
        *,
        optional: t.Literal[True],
    ) -> CommunityEntity | None: ...


class MemberServiceContextT[
    UserLookupT = DefaultUserLookupT,
](t.Protocol):
    @t.overload
    def member(
        self,
        user_lookup: UserCreationDataT | CTX_DEFAULT | UserLookupT,
        community: CommunityEntity,
        *,
        optional: t.Literal[False] = False,
    ) -> MemberEntity: ...

    @t.overload
    def member(
        self,
        user_lookup: UserCreationDataT | CTX_DEFAULT | UserLookupT,
        community: CommunityEntity,
        *,
        optional: t.Literal[True],
    ) -> MemberEntity | None: ...


class ListServiceContextT[
    ListNameT = DefaultListNameT,
](t.Protocol):
    @t.overload
    def list(
        self,
        community: CommunityEntity,
        member: MemberEntity,
        list_name: ListNameStr | ListNameT,
        *,
        optional: t.Literal[False] = False,
    ) -> ListEntity: ...

    @t.overload
    def list(
        self,
        community: CommunityEntity,
        member: MemberEntity,
        list_name: ListNameStr | ListNameT,
        *,
        optional: t.Literal[True],
    ) -> ListEntity | None: ...


class UserCommunityMemberServiceContextT[
    UserLookupT = DefaultUserLookupT,
    CommunityNameT = DefaultCommunityNameT,
](t.Protocol):
    def user_community_member(
        self,
        user_lookup: UserCreationDataT | CTX_DEFAULT | UserLookupT,
        community_name: CommunityNameStr | CommunityNameT,
    ) -> UserCommunityMember: ...


class UserCommunityMemberListServiceContextT[
    UserLookupT = DefaultUserLookupT,
    CommunityNameT = DefaultCommunityNameT,
    ListNameT = DefaultListNameT,
](t.Protocol):
    def user_community_member_list(
        self,
        user_lookup: UserCreationDataT | CTX_DEFAULT | UserLookupT,
        community_name: CommunityNameStr | CommunityNameT,
        list_name: ListNameStr | ListNameT,
    ) -> UserCommunityMemberList: ...


class GenericServiceContextT[
    UserLookupT = DefaultUserLookupT,
    CommunityNameT = DefaultCommunityNameT,
    ListNameT = DefaultListNameT,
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
):
    ...


type AnyServiceContextT = DiscordServiceContext | ApiServiceContext

# ---------------------------------------------------------------------------
# Assignment checks (pyright only, never called)
# ---------------------------------------------------------------------------

def _type_check_api(ctx: ApiServiceContext) -> None:
    _: GenericServiceContextT[
        UserCreationDataT | CTX_DEFAULT | UserID,
        CommunityNameStr,
        ListNameStr,
    ] = ctx


def _type_check_discord(ctx: DiscordServiceContext) -> None:
    _: GenericServiceContextT[
        DefaultUserLookupT,
        CTX_DEFAULT,
        CTX_DEFAULT,
    ] = ctx