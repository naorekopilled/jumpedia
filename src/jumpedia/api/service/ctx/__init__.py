import typing as t
from dataclasses import dataclass, field

from jumpedia.shared.domain.entities.community import CommunityEntity
from jumpedia.shared.domain.entities.list import ListEntity
from jumpedia.shared.domain.entities.member import MemberEntity
from jumpedia.shared.domain.entities.user import UserEntity
from jumpedia.shared.domain.enums.concept import Concept
from jumpedia.shared.domain.errors.business import (
    NotFoundByName,
    UserNotFoundById,
)
from jumpedia.shared.domain.sentinels.default import CTX_DEFAULT
from jumpedia.shared.domain.typing.community import CommunityID
from jumpedia.shared.domain.typing.list import ListID
from jumpedia.shared.domain.typing.member import ActorMemberEntity
from jumpedia.shared.domain.typing.user import ActorUserEntity, UserCreationDataT, UserID
from jumpedia.shared.domain.value_objects.community import CommunityNameStr
from jumpedia.shared.domain.value_objects.list import ListNameStr
from jumpedia.shared.service.ctx.containers import (
    UserCommunity,
    UserCommunityMember,
    UserCommunityMemberList,
)
from jumpedia.shared.service.ctx.protocols import GenericServiceContextT
from jumpedia.shared.infrastructure.repository.repositories.community import CommunityRepository
from jumpedia.shared.infrastructure.repository.repositories.list import ListRepository
from jumpedia.shared.infrastructure.repository.repositories.member import MemberRepository
from jumpedia.shared.infrastructure.repository.repositories.user import UserRepository

type UserLookupT = UserCreationDataT | CTX_DEFAULT | UserID
type CommunityLookupT = CommunityID
type ListLookupT = ListID


@dataclass(frozen=True, slots=True)
class ServiceContext:
    @dataclass(frozen=True, slots=True)
    class _Cache:
        users: dict[
            UserID,
            UserEntity | None,
        ] = field(init=False, default_factory=dict)

        communities: dict[
            CommunityID,
            CommunityEntity | None,
        ] = field(init=False, default_factory=dict)

        members: dict[
            tuple[UserID, CommunityID],
            MemberEntity | None,
        ] = field(init=False, default_factory=dict)

        lists: dict[
            tuple[CommunityID, ListID],
            ListEntity | None,
        ] = field(init=False, default_factory=dict)

    _user: UserEntity

    _user_repository: UserRepository
    _community_repository: CommunityRepository
    _member_repository: MemberRepository
    _list_repository: ListRepository

    _cache: _Cache = field(init=False, default_factory=_Cache)

    def __post_init__(self) -> None:
        self._cache.users[self._user.user_id] = self._user

    def _resolve_user_id(self, user_lookup: UserLookupT) -> UserID:
        if user_lookup is CTX_DEFAULT:
            return self._user.user_id

        if isinstance(user_lookup, int):
            user_lookup = t.cast(UserID, user_lookup)
            return user_lookup

        return user_lookup.user_id

    # -- primitives ---------------------------------------------------------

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
        user_lookup: UserLookupT,
        *,
        optional: t.Literal[True],
    ) -> UserEntity | None: ...

    @t.overload
    def user(
        self,
        user_lookup: UserLookupT,
        *,
        optional: t.Literal[False] = False,
    ) -> UserEntity: ...

    def user(
        self,
        user_lookup: UserLookupT,
        *,
        optional: bool = False,
    ) -> UserEntity | None:
        key = self._resolve_user_id(user_lookup)

        if key not in self._cache.users:
            self._cache.users[key] = self._user_repository.get_by_user_id(key)

        entity = self._cache.users[key]

        if entity is None and not optional:
            raise UserNotFoundById(key)

        return entity

    @t.overload
    def community(
        self,
        community_lookup: CommunityLookupT,
        *,
        optional: t.Literal[True],
    ) -> CommunityEntity | None: ...

    @t.overload
    def community(
        self,
        community_lookup: CommunityLookupT,
        *,
        optional: t.Literal[False] = False,
    ) -> CommunityEntity: ...

    def community(
        self,
        community_lookup: CommunityLookupT,
        *,
        optional: bool = False,
    ) -> CommunityEntity | None:
        if community_lookup not in self._cache.communities:
            self._cache.communities[community_lookup] = (
                self._community_repository.get_by_community_id(community_lookup)
            )

        entity = self._cache.communities[community_lookup]

        if entity is None and not optional:
            raise UserNotFoundById(Concept.COMMUNITY, community_lookup)

        return entity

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
        user: ActorUserEntity,
        community: CommunityEntity,
        *,
        optional: t.Literal[False] = False,
    ) -> ActorMemberEntity: ...

    @t.overload
    def member(
        self,
        user: UserEntity,
        community: CommunityEntity,
        *,
        optional: t.Literal[True],
    ) -> MemberEntity | None: ...

    @t.overload
    def member(
        self,
        user: UserEntity,
        community: CommunityEntity,
        *,
        optional: t.Literal[False] = False,
    ) -> MemberEntity: ...

    def member(
        self,
        user: UserEntity,
        community: CommunityEntity,
        *,
        optional: bool = False,
    ) -> MemberEntity | None:
        user_id = self._resolve_user_id(user)
        key = (user_id, community.community_id)

        if key not in self._cache.members:
            self._cache.members[key] = (
                self._member_repository.get_by_user_id_and_community_id(
                    user_id,
                    community.community_id,
                )
            )

        entity = self._cache.members[key]

        if entity is None and not optional:
            raise UserNotFoundById(user_id)

        return entity

    @t.overload
    def list(
        self,
        community: CommunityEntity,
        member: MemberEntity,  # Not needed but here so API is consistent
        list_lookup: ListLookupT,
        *,
        optional: t.Literal[True],
    ) -> ListEntity | None: ...

    @t.overload
    def list(
        self,
        community: CommunityEntity,
        member: MemberEntity,  # Not needed but here so API is consistent
        list_lookup: ListLookupT,
        *,
        optional: t.Literal[False] = False,
    ) -> ListEntity: ...

    def list(
        self,
        community: CommunityEntity,
        member: MemberEntity,  # Not needed but here so API is consistent
        list_lookup: ListLookupT,
        *,
        optional: bool = False,
    ) -> ListEntity | None:
        del member

        key = (community.community_id, list_lookup)

        if key not in self._cache.lists:
            self._cache.lists[key] = self._list_repository.get_by_community_id_and_name(
                community.community_id,
                list_lookup,
            )

        entity = self._cache.lists[key]

        if entity is None and not optional:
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
        entity = self.list(community, member, list_lookup)
        return UserCommunityMemberList(user, community, member, entity)


def _type_check_api(ctx: ServiceContext) -> None:
    _: GenericServiceContextT[
        UserLookupT,
        CommunityLookupT,
        ListLookupT,
    ] = ctx
