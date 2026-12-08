import typing as t
from dataclasses import dataclass, field

from jumpedia.domain.entities.community import CommunityEntity
from jumpedia.domain.entities.list import ListEntity
from jumpedia.domain.entities.member import MemberEntity
from jumpedia.domain.entities.user import UserEntity
from jumpedia.domain.enums.concept import Concept
from jumpedia.domain.enums.rank import CommunityRank, MetaRank, ServerRank
from jumpedia.domain.errors.business import (
    NoDefaultSelectedList,
    NotFoundByName,
    NotInCommunity,
)
from jumpedia.domain.sentinels.default import CTX_DEFAULT
from jumpedia.domain.typing.community import CommunityID
from jumpedia.domain.typing.member import MemberID
from jumpedia.domain.typing.server import ServerID
from jumpedia.domain.typing.user import UserID
from jumpedia.domain.value_objects.community import CommunityNameStr
from jumpedia.domain.value_objects.list import ListNameStr
from jumpedia.repositories.community import CommunityRepository
from jumpedia.repositories.dtos.member import MemberInsert
from jumpedia.repositories.dtos.user import UserInsert
from jumpedia.repositories.list import ListRepository
from jumpedia.repositories.member import MemberRepository
from jumpedia.repositories.user import UserRepository
from jumpedia.services.contexts.containers import (
    UserCommunityMember,
    UserCommunityMemberList,
)
from jumpedia.services.contexts.typing import (
    UserCreationDataT,
)

type DiscordUserLookupT = UserCreationDataT | CTX_DEFAULT
type DiscordCommunityNameT = CommunityNameStr | CTX_DEFAULT
type DiscordListNameT = ListNameStr | CTX_DEFAULT


@dataclass(frozen=True, slots=True)
class DiscordServiceContext:
    @dataclass(frozen=True, slots=True)
    class _Cache:
        users: dict[
            UserID,
            UserEntity,
        ] = field(init=False, default_factory=dict)

        communities: dict[
            DiscordCommunityNameT,
            CommunityEntity | None,
        ] = field(init=False, default_factory=dict)

        members: dict[
            tuple[UserID, CommunityID],
            MemberEntity,
        ] = field(init=False, default_factory=dict)

        lists: dict[
            tuple[CommunityID, MemberID, DiscordListNameT],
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

    def user(
        self,
        user_lookup: DiscordUserLookupT,
        *,
        optional: bool = False,
    ) -> UserEntity:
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
        community_name: DiscordCommunityNameT,
        *,
        optional: t.Literal[False] = False,
    ) -> CommunityEntity: ...

    @t.overload
    def community(
        self,
        community_name: DiscordCommunityNameT,
        *,
        optional: t.Literal[True],
    ) -> CommunityEntity | None: ...

    def community(
        self,
        community_name: DiscordCommunityNameT,
        *,
        optional: bool = False,
    ) -> CommunityEntity | None:
        if community_name not in self._cache.communities:
            if community_name is CTX_DEFAULT:
                found = self._community_repository.get_by_server_id(self._server_id)
            else:
                found = self._community_repository.get_by_name(community_name)

            self._cache.communities[community_name] = found

        entity = self._cache.communities[community_name]

        if entity is None and not optional:
            if community_name is CTX_DEFAULT:
                raise NotInCommunity()

            raise NotFoundByName(Concept.COMMUNITY, community_name)

        return entity

    def member(
        self,
        user_lookup: DiscordUserLookupT,
        community: CommunityEntity,
        *,
        optional: bool = False,
    ) -> MemberEntity:
        # Discord members are created on demand, so `optional` has no effect.
        user = self.user(user_lookup)  # also guarantees the user exists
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
        list_name: DiscordListNameT,
        *,
        optional: t.Literal[False] = False,
    ) -> ListEntity: ...

    @t.overload
    def list(
        self,
        community: CommunityEntity,
        member: MemberEntity,
        list_name: DiscordListNameT,
        *,
        optional: t.Literal[True],
    ) -> ListEntity | None: ...

    def list(
        self,
        community: CommunityEntity,
        member: MemberEntity,
        list_name: DiscordListNameT,
        *,
        optional: bool = False,
    ) -> ListEntity | None:
        key = (community.community_id, member.member_id, list_name)

        if key not in self._cache.lists:
            if list_name is CTX_DEFAULT:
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
                    list_name,
                )

            self._cache.lists[key] = found

        entity = self._cache.lists[key]

        if entity is None and not optional:
            if list_name is CTX_DEFAULT:
                raise NoDefaultSelectedList(community)

            raise NotFoundByName(Concept.LIST, list_name)

        return entity

    # -- conveniences (never optional, everything raises) -------------------

    def user_community_member(
        self,
        user_lookup: DiscordUserLookupT,
        community_name: DiscordCommunityNameT,
    ) -> UserCommunityMember:
        user = self.user(user_lookup)
        community = self.community(community_name)
        member = self.member(user_lookup, community)
        return UserCommunityMember(user, community, member)

    def user_community_member_list(
        self,
        user_lookup: DiscordUserLookupT,
        community_name: DiscordCommunityNameT,
        list_name: DiscordListNameT,
    ) -> UserCommunityMemberList:
        user, community, member = self.user_community_member(
            user_lookup, community_name
        )
        entity = self.list(community, member, list_name)
        return UserCommunityMemberList(user, community, member, entity)
