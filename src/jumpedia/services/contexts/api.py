import typing as t
from dataclasses import dataclass, field

from jumpedia.domain.entities.community import CommunityEntity
from jumpedia.domain.entities.list import ListEntity
from jumpedia.domain.entities.member import MemberEntity
from jumpedia.domain.entities.user import UserEntity
from jumpedia.domain.enums.concept import Concept
from jumpedia.domain.errors.business import (
    NotFoundByIdExpected,
    NotFoundByName,
)
from jumpedia.domain.sentinels.default import CTX_DEFAULT
from jumpedia.domain.typing.community import CommunityID
from jumpedia.domain.typing.user import UserID
from jumpedia.domain.value_objects.community import CommunityNameStr
from jumpedia.domain.value_objects.list import ListNameStr
from jumpedia.repositories.community import CommunityRepository
from jumpedia.repositories.list import ListRepository
from jumpedia.repositories.member import MemberRepository
from jumpedia.repositories.user import UserRepository
from jumpedia.services.contexts.containers import (
    UserCommunityMember,
    UserCommunityMemberList,
)
from jumpedia.services.contexts.typing import (
    GenericCommunityNameT,
    GenericListNameT,
    GenericUserLookupT,
)

type ApiUserLookupT = GenericUserLookupT[UserID]
type ApiCommunityNameT = GenericCommunityNameT[t.Never]
type ApiListNameT = GenericListNameT[t.Never]


@dataclass(frozen=True, slots=True)
class ApiServiceContext:
    @dataclass(frozen=True, slots=True)
    class _Cache:
        users: dict[
            UserID,
            UserEntity | None,
        ] = field(init=False, default_factory=dict)

        communities: dict[
            CommunityNameStr,
            CommunityEntity | None,
        ] = field(init=False, default_factory=dict)

        members: dict[
            tuple[UserID, CommunityID],
            MemberEntity | None,
        ] = field(init=False, default_factory=dict)

        lists: dict[
            tuple[CommunityID, ListNameStr],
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

    def _resolve_user_id(self, user_lookup: ApiUserLookupT) -> UserID:
        if user_lookup is CTX_DEFAULT:
            return self._user.user_id

        if isinstance(user_lookup, int):
            return user_lookup  # ty: ignore[invalid-explicit-return]

        return user_lookup.user_id

    # -- primitives ---------------------------------------------------------

    @t.overload
    def user(
        self,
        user_lookup: ApiUserLookupT,
        *,
        optional: t.Literal[True],
    ) -> UserEntity | None: ...

    @t.overload
    def user(
        self,
        user_lookup: ApiUserLookupT,
        *,
        optional: t.Literal[False] = False,
    ) -> UserEntity: ...

    def user(
        self,
        user_lookup: ApiUserLookupT,
        *,
        optional: bool = False,
    ) -> UserEntity | None:
        key = self._resolve_user_id(user_lookup)

        if key not in self._cache.users:
            self._cache.users[key] = self._user_repository.get_by_user_id(key)

        entity = self._cache.users[key]

        if entity is None and not optional:
            raise NotFoundByIdExpected(UserEntity, key)

        return entity

    @t.overload
    def community(
        self,
        community_name: ApiCommunityNameT,
        *,
        optional: t.Literal[True],
    ) -> CommunityEntity | None: ...

    @t.overload
    def community(
        self,
        community_name: ApiCommunityNameT,
        *,
        optional: t.Literal[False] = False,
    ) -> CommunityEntity: ...

    def community(
        self,
        community_name: ApiCommunityNameT,
        *,
        optional: bool = False,
    ) -> CommunityEntity | None:
        if community_name not in self._cache.communities:
            self._cache.communities[community_name] = (
                self._community_repository.get_by_name(community_name)
            )

        entity = self._cache.communities[community_name]

        if entity is None and not optional:
            raise NotFoundByName(Concept.COMMUNITY, community_name)

        return entity

    @t.overload
    def member(
        self,
        user_lookup: ApiUserLookupT,
        community: CommunityEntity,
        *,
        optional: t.Literal[True],
    ) -> MemberEntity | None: ...

    @t.overload
    def member(
        self,
        user_lookup: ApiUserLookupT,
        community: CommunityEntity,
        *,
        optional: t.Literal[False] = False,
    ) -> MemberEntity: ...

    def member(
        self,
        user_lookup: ApiUserLookupT,
        community: CommunityEntity,
        *,
        optional: bool = False,
    ) -> MemberEntity | None:
        user_id = self._resolve_user_id(user_lookup)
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
            raise NotFoundByIdExpected(MemberEntity, user_id)

        return entity

    @t.overload
    def list(
        self,
        community: CommunityEntity,
        member: MemberEntity,  # Not needed but here so API is consistent
        list_name: ApiListNameT,
        *,
        optional: t.Literal[True],
    ) -> ListEntity | None: ...

    @t.overload
    def list(
        self,
        community: CommunityEntity,
        member: MemberEntity,  # Not needed but here so API is consistent
        list_name: ApiListNameT,
        *,
        optional: t.Literal[False] = False,
    ) -> ListEntity: ...

    def list(
        self,
        community: CommunityEntity,
        member: MemberEntity,  # Not needed but here so API is consistent
        list_name: ApiListNameT,
        *,
        optional: bool = False,
    ) -> ListEntity | None:
        del member

        key = (community.community_id, list_name)

        if key not in self._cache.lists:
            self._cache.lists[key] = self._list_repository.get_by_community_id_and_name(
                community.community_id,
                list_name,
            )

        entity = self._cache.lists[key]

        if entity is None and not optional:
            raise NotFoundByName(Concept.LIST, list_name)

        return entity

    # -- conveniences (never optional, everything raises) -------------------

    def user_community_member(
        self,
        user_lookup: ApiUserLookupT,
        community_name: ApiCommunityNameT,
    ) -> UserCommunityMember:
        user = self.user(user_lookup)
        community = self.community(community_name)
        member = self.member(user_lookup, community)
        return UserCommunityMember(user, community, member)

    def user_community_member_list(
        self,
        user_lookup: ApiUserLookupT,
        community_name: ApiCommunityNameT,
        list_name: ApiListNameT,
    ) -> UserCommunityMemberList:
        user, community, member = self.user_community_member(
            user_lookup, community_name
        )
        entity = self.list(community, member, list_name)
        return UserCommunityMemberList(user, community, member, entity)
