import typing as t
from dataclasses import dataclass, field

from jumpedia.shared.domain.entities.community import CommunityEntity
from jumpedia.shared.domain.entities.list import ListEntity
from jumpedia.shared.domain.entities.member import MemberEntity
from jumpedia.shared.domain.entities.user import UserEntity
from jumpedia.shared.domain.enums.concept import Concept
from jumpedia.shared.domain.enums.rank import CommunityRank, MetaRank, ServerRank
from jumpedia.shared.domain.errors.business import (
    NoDefaultSelectedList,
    NotFoundByName,
    NotInCommunity,
)
from jumpedia.shared.domain.sentinels.default import CTX_DEFAULT
from jumpedia.shared.domain.typing.community import CommunityID
from jumpedia.shared.domain.typing.member import ActorMemberEntity, MemberID
from jumpedia.shared.domain.typing.server import ServerID
from jumpedia.shared.domain.typing.user import ActorUserEntity, UserCreationDataT, UserID
from jumpedia.shared.domain.value_objects.community import CommunityNameStr
from jumpedia.shared.domain.value_objects.list import ListNameStr
from jumpedia.shared.service.ctx.containers import (
    UserCommunity,
    UserCommunityMember,
    UserCommunityMemberList,
)
from jumpedia.shared.service.ctx.protocols import (
    GenericServerServiceContextT,
)
from jumpedia.shared.infrastructure.repository.repositories.community import CommunityRepository
from jumpedia.shared.infrastructure.repository.dtos.member import MemberInsert
from jumpedia.shared.infrastructure.repository.dtos.user import UserInsert
from jumpedia.shared.infrastructure.repository.repositories.list import ListRepository
from jumpedia.shared.infrastructure.repository.repositories.member import MemberRepository
from jumpedia.shared.infrastructure.repository.repositories.user import UserRepository

type UserLookupT = UserCreationDataT | CTX_DEFAULT
type CommunityLookupT = CommunityNameStr | CTX_DEFAULT
type ListLookupT = ListNameStr | CTX_DEFAULT


@dataclass(frozen=True, slots=True)
class ServiceContext:
    @dataclass(frozen=True, slots=True)
    class _Cache:
        users: dict[
            UserID,
            UserEntity,
        ] = field(init=False, default_factory=dict)

        communities: dict[
            CommunityLookupT,
            CommunityEntity | None,
        ] = field(init=False, default_factory=dict)

        members: dict[
            tuple[UserID, CommunityID],
            MemberEntity,
        ] = field(init=False, default_factory=dict)

        lists: dict[
            tuple[CommunityID, MemberID, ListLookupT],
            ListEntity | None,
        ] = field(init=False, default_factory=dict)

    _user: UserEntity
    _server_id: ServerID
    _server_rank: ServerRank

    _user_repository: UserRepository
    _community_repository: CommunityRepository
    _member_repository: MemberRepository
    _list_repository: ListRepository

    _cache: _Cache = field(init=False, default_factory=_Cache)

    def __post_init__(self) -> None:
        self._cache.users[self._user.user_id] = self._user

    def server_id(self) -> ServerID:
        return self._server_id

    def server_rank(self) -> ServerRank:
        return self._server_rank

    # -- primitives ---------------------------------------------------------

    @t.overload
    def user(
        self,
        user_lookup: CTX_DEFAULT,
        *,
        optional: bool = False,
    ) -> ActorUserEntity: ...

    @t.overload
    def user(
        self,
        user_lookup: UserLookupT,
        *,
        optional: bool = False,
    ) -> UserEntity: ...

    def user(
        self,
        user_lookup: UserLookupT,
        *,
        optional: bool = False,
    ) -> ActorUserEntity | UserEntity:
        del optional

        # Discord users are created on demand, so `optional` has no effect.
        if user_lookup is CTX_DEFAULT:
            return self._user

        key = user_lookup.user_id

        if key in self._cache.users:
            return self._cache.users[key]

        user = self._user_repository.get_by_user_id(key)

        if user is None:
            user = self._user_repository.create(
                UserInsert(key, user_lookup.name, MetaRank.DEFAULT)
            )

        self._cache.users[key] = user

        return user

    @t.overload
    def community(
        self,
        community_lookup: CommunityLookupT,
        *,
        optional: t.Literal[False] = False,
    ) -> CommunityEntity: ...

    @t.overload
    def community(
        self,
        community_lookup: CommunityLookupT,
        *,
        optional: t.Literal[True],
    ) -> CommunityEntity | None: ...

    def community(
        self,
        community_lookup: CommunityLookupT,
        *,
        optional: bool = False,
    ) -> CommunityEntity | None:
        if community_lookup not in self._cache.communities:
            if community_lookup is CTX_DEFAULT:
                found = self._community_repository.get_by_server_id(self._server_id)
            else:
                found = self._community_repository.get_by_name(community_lookup)

            self._cache.communities[community_lookup] = found

        entity = self._cache.communities[community_lookup]

        if entity is None and not optional:
            if community_lookup is CTX_DEFAULT:
                raise NotInCommunity()

            raise NotFoundByName(Concept.COMMUNITY, community_lookup)

        return entity

    @t.overload
    def member(
        self,
        user: ActorUserEntity,
        community: CommunityEntity,
        *,
        optional: bool = False,
    ) -> ActorMemberEntity: ...

    @t.overload
    def member(
        self,
        user: UserEntity,
        community: CommunityEntity,
        *,
        optional: bool = False,
    ) -> MemberEntity: ...

    def member(
        self,
        user: UserEntity,
        community: CommunityEntity,
        *,
        optional: bool = False,
    ) -> MemberEntity:
        # Discord members are created on demand, so `optional` has no effect.
        user = self.user(user)  # also guarantees the user exists
        key = (user.user_id, community.community_id)

        if key in self._cache.members:
            return self._cache.members[key]

        member = self._member_repository.get_by_user_id_and_community_id(
            user.user_id,
            community.community_id,
        )

        if member is None:
            member = self._member_repository.create(
                MemberInsert(
                    user.user_id, community.community_id, CommunityRank.DEFAULT, None
                )
            )

        self._cache.members[key] = member

        return member

    @t.overload
    def list(
        self,
        community: CommunityEntity,
        member: MemberEntity,
        list_lookup: ListLookupT,
        *,
        optional: t.Literal[False] = False,
    ) -> ListEntity: ...

    @t.overload
    def list(
        self,
        community: CommunityEntity,
        member: MemberEntity,
        list_lookup: ListLookupT,
        *,
        optional: t.Literal[True],
    ) -> ListEntity | None: ...

    def list(
        self,
        community: CommunityEntity,
        member: MemberEntity,
        list_lookup: ListLookupT,
        *,
        optional: bool = False,
    ) -> ListEntity | None:
        key = (community.community_id, member.member_id, list_lookup)

        if key not in self._cache.lists:
            if list_lookup is CTX_DEFAULT:
                list_id_to_fetch = (
                    member.selected_list_id or community.default_selected_list_id
                )

                found = (
                    None
                    if list_id_to_fetch is None
                    else self._list_repository.get_by_id_or_raise(list_id_to_fetch)
                )
            else:
                found = self._list_repository.get_by_community_id_and_name(
                    community.community_id,
                    list_lookup,
                )

            self._cache.lists[key] = found

        entity = self._cache.lists[key]

        if entity is None and not optional:
            if list_lookup is CTX_DEFAULT:
                raise NoDefaultSelectedList(community)

            raise NotFoundByName(Concept.LIST, list_lookup)

        return entity

    # -- conveniences (never optional, everything raises) -------------------

    @t.overload
    def user_community(
        self,
        user_lookup: CTX_DEFAULT,
        community_lookup: CommunityLookupT,
    ) -> UserCommunity[ActorUserEntity]: ...

    @t.overload
    def user_community(
        self,
        user_lookup: UserLookupT,
        community_lookup: CommunityLookupT,
    ) -> UserCommunity[UserEntity]: ...

    def user_community(
        self,
        user_lookup: UserLookupT,
        community_lookup: CommunityLookupT,
    ) -> UserCommunity[UserEntity]:
        user = self.user(user_lookup)
        community = self.community(community_lookup)
        return UserCommunity(user, community)

    @t.overload
    def user_community_member(
        self,
        user_lookup: CTX_DEFAULT,
        community_lookup: CommunityLookupT,
    ) -> UserCommunityMember[ActorUserEntity, ActorMemberEntity]: ...

    @t.overload
    def user_community_member(
        self,
        user_lookup: UserLookupT,
        community_lookup: CommunityLookupT,
    ) -> UserCommunityMember[UserEntity, MemberEntity]: ...

    def user_community_member(
        self,
        user_lookup: UserLookupT,
        community_lookup: CommunityLookupT,
    ) -> UserCommunityMember[UserEntity, MemberEntity]:
        user, community = self.user_community(user_lookup, community_lookup)
        member = self.member(user, community)
        return UserCommunityMember(user, community, member)

    @t.overload
    def user_community_member_list(
        self,
        user_lookup: CTX_DEFAULT,
        community_lookup: CommunityLookupT,
        list_lookup: ListLookupT,
    ) -> UserCommunityMemberList[ActorUserEntity, ActorMemberEntity]: ...

    @t.overload
    def user_community_member_list(
        self,
        user_lookup: UserLookupT,
        community_lookup: CommunityLookupT,
        list_lookup: ListLookupT,
    ) -> UserCommunityMemberList[UserEntity, MemberEntity]: ...

    def user_community_member_list(
        self,
        user_lookup: UserLookupT,
        community_lookup: CommunityLookupT,
        list_lookup: ListLookupT,
    ) -> UserCommunityMemberList[UserEntity, MemberEntity]:
        user, community, member = self.user_community_member(
            user_lookup, community_lookup
        )
        lst = self.list(community, member, list_lookup)
        return UserCommunityMemberList(user, community, member, lst)


def _type_check_discord(ctx: ServiceContext) -> None:
    _: GenericServerServiceContextT[
        UserLookupT,
        CommunityLookupT,
        ListLookupT,
    ] = ctx
