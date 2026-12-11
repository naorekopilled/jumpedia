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
from jumpedia.domain.typing.member import ActorMemberEntity, MemberID
from jumpedia.domain.typing.server import ServerID
from jumpedia.domain.typing.user import ActorUserEntity, UserCreationDataT, UserID
from jumpedia.domain.value_objects.community import CommunityNameStr
from jumpedia.domain.value_objects.list import ListNameStr
from jumpedia.repositories.community import CommunityRepository
from jumpedia.repositories.dtos.member import MemberInsert
from jumpedia.repositories.dtos.user import UserInsert
from jumpedia.repositories.list import ListRepository
from jumpedia.repositories.member import MemberRepository
from jumpedia.repositories.user import UserRepository
from jumpedia.services.contexts.containers import (
    UserCommunity,
    UserCommunityMember,
    UserCommunityMemberList,
)

type DiscordUserLookupT = UserCreationDataT | CTX_DEFAULT
type DiscordCommunityLookupT = CommunityNameStr | CTX_DEFAULT
type DiscordListLookupT = ListNameStr | CTX_DEFAULT


@dataclass(frozen=True, slots=True)
class DiscordServiceContext:
    @dataclass(frozen=True, slots=True)
    class _Cache:
        users: dict[
            UserID,
            UserEntity,
        ] = field(init=False, default_factory=dict)

        communities: dict[
            DiscordCommunityLookupT,
            CommunityEntity | None,
        ] = field(init=False, default_factory=dict)

        members: dict[
            tuple[UserID, CommunityID],
            MemberEntity,
        ] = field(init=False, default_factory=dict)

        lists: dict[
            tuple[CommunityID, MemberID, DiscordListLookupT],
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
        user_lookup: DiscordUserLookupT,
        *,
        optional: bool = False,
    ) -> UserEntity: ...

    def user(
        self,
        user_lookup: DiscordUserLookupT,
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
        community_lookup: DiscordCommunityLookupT,
        *,
        optional: t.Literal[False] = False,
    ) -> CommunityEntity: ...

    @t.overload
    def community(
        self,
        community_lookup: DiscordCommunityLookupT,
        *,
        optional: t.Literal[True],
    ) -> CommunityEntity | None: ...

    def community(
        self,
        community_lookup: DiscordCommunityLookupT,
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
        list_lookup: DiscordListLookupT,
        *,
        optional: t.Literal[False] = False,
    ) -> ListEntity: ...

    @t.overload
    def list(
        self,
        community: CommunityEntity,
        member: MemberEntity,
        list_lookup: DiscordListLookupT,
        *,
        optional: t.Literal[True],
    ) -> ListEntity | None: ...

    def list(
        self,
        community: CommunityEntity,
        member: MemberEntity,
        list_lookup: DiscordListLookupT,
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
        community_lookup: DiscordCommunityLookupT,
    ) -> UserCommunity[ActorUserEntity]: ...

    @t.overload
    def user_community(
        self,
        user_lookup: DiscordUserLookupT,
        community_lookup: DiscordCommunityLookupT,
    ) -> UserCommunity[UserEntity]: ...

    def user_community(
        self,
        user_lookup: DiscordUserLookupT,
        community_lookup: DiscordCommunityLookupT,
    ) -> UserCommunity[UserEntity]:
        user = self.user(user_lookup)
        community = self.community(community_lookup)
        return UserCommunity(user, community)

    @t.overload
    def user_community_member(
        self,
        user_lookup: CTX_DEFAULT,
        community_lookup: DiscordCommunityLookupT,
    ) -> UserCommunityMember[ActorUserEntity, ActorMemberEntity]: ...

    @t.overload
    def user_community_member(
        self,
        user_lookup: DiscordUserLookupT,
        community_lookup: DiscordCommunityLookupT,
    ) -> UserCommunityMember[UserEntity, MemberEntity]: ...

    def user_community_member(
        self,
        user_lookup: DiscordUserLookupT,
        community_lookup: DiscordCommunityLookupT,
    ) -> UserCommunityMember[UserEntity, MemberEntity]:
        user, community = self.user_community(user_lookup, community_lookup)
        member = self.member(user, community)
        return UserCommunityMember(user, community, member)

    @t.overload
    def user_community_member_list(
        self,
        user_lookup: CTX_DEFAULT,
        community_lookup: DiscordCommunityLookupT,
        list_lookup: DiscordListLookupT,
    ) -> UserCommunityMemberList[ActorUserEntity, ActorMemberEntity]: ...

    @t.overload
    def user_community_member_list(
        self,
        user_lookup: DiscordUserLookupT,
        community_lookup: DiscordCommunityLookupT,
        list_lookup: DiscordListLookupT,
    ) -> UserCommunityMemberList[UserEntity, MemberEntity]: ...

    def user_community_member_list(
        self,
        user_lookup: DiscordUserLookupT,
        community_lookup: DiscordCommunityLookupT,
        list_lookup: DiscordListLookupT,
    ) -> UserCommunityMemberList[UserEntity, MemberEntity]:
        user, community, member = self.user_community_member(
            user_lookup, community_lookup
        )
        lst = self.list(community, member, list_lookup)
        return UserCommunityMemberList(user, community, member, lst)
