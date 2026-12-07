import typing as t
from dataclasses import dataclass, field

from jumpedia.domain.entities.community import CommunityEntity
from jumpedia.domain.entities.list import ListEntity
from jumpedia.domain.entities.member import MemberEntity
from jumpedia.domain.entities.user import UserEntity
from jumpedia.domain.enums.concept import Concept
from jumpedia.domain.enums.rank import ServerRank
from jumpedia.domain.errors.business import (
    NoDefaultSelectedList,
    NotFoundByIdExpected,
    NotFoundByName,
    NotInCommunity,
)
from jumpedia.domain.sentinels.default import CTX_DEFAULT
from jumpedia.domain.typing.member import MemberID
from jumpedia.domain.typing.server import ServerID
from jumpedia.domain.typing.user import UserID
from jumpedia.domain.value_objects.community import CommunityNameStr
from jumpedia.domain.value_objects.list import ListNameStr
from jumpedia.domain.value_objects.member import OptionalMemberWrapper
from jumpedia.domain.value_objects.user import UserNameStr
from jumpedia.services.dtos.user import BasicUserData

class UserCreationDataT(t.Protocol):
    @property
    def user_id(self) -> UserID:
        ...

    @property
    def name(self) -> UserNameStr:
        ...
    
@dataclass(frozen=True, slots=True)
class DiscordServiceContext:
    @dataclass(frozen=True, slots=True)
    class _Cache:
        users: dict[
            UserID,
            UserEntity
        ] = field(init=False, default_factory=dict)

        communities: dict[
            CommunityNameStr | CTX_DEFAULT,
            CommunityEntity | None,
        ] = field(init=False, default_factory=dict)

        members: dict[
            tuple[UserID | CTX_DEFAULT, CommunityNameStr | CTX_DEFAULT],
            MemberEntity,
        ] = field(init=False, default_factory=dict)

        lists: dict[
            tuple[UserID | CTX_DEFAULT, CommunityNameStr | CTX_DEFAULT, ListNameStr | CTX_DEFAULT],
            ListEntity | None,
        ] = field(init=False, default_factory=dict)

    _user: UserEntity
    _server_id: ServerID
    _server_rank: ServerRank

    _get_user: t.Callable[[UserCreationDataT], UserEntity]
    _get_community: t.Callable[
        [DiscordServiceContext, CommunityNameStr | CTX_DEFAULT],
        CommunityEntity | None,
    ]
    _get_member: t.Callable[
        [
            DiscordServiceContext,
            UserCreationDataT | CTX_DEFAULT,
            CommunityNameStr | CTX_DEFAULT,
        ],
        MemberEntity,
    ]
    _get_list: t.Callable[
        [
            DiscordServiceContext,
            UserCreationDataT | CTX_DEFAULT,
            CommunityNameStr | CTX_DEFAULT,
            ListNameStr | CTX_DEFAULT,
        ],
        ListEntity | None,
    ]

    _cache: _Cache = field(init=False, default_factory=_Cache)

    def user(self, user_lookup: UserCreationDataT | CTX_DEFAULT, *, optional: bool = False) -> UserEntity:
        if user_lookup is CTX_DEFAULT:
            return self._user

        key = user_lookup.user_id

        if key not in self._cache.users:
            self._cache.users[key] = self._get_user(user_lookup)

        return self._cache.users[key]

    def server_id(self) -> ServerID:
        return self._server_id

    def server_rank(self) -> ServerRank:
        return self._server_rank

    @t.overload
    def community(
        self,
        community_name: CommunityNameStr | CTX_DEFAULT,
        *,
        optional: t.Literal[False] = False,
    ) -> CommunityEntity: ...

    @t.overload
    def community(
        self,
        community_name: CommunityNameStr | CTX_DEFAULT,
        *,
        optional: t.Literal[True],
    ) -> CommunityEntity | None: ...

    def community(
        self,
        community_name: CommunityNameStr | CTX_DEFAULT,
        *,
        optional: bool = False,
    ) -> CommunityEntity | None:
        if community_name not in self._cache.communities:
            self._cache.communities[community_name] = self._get_community(
                self, community_name
            )

        community = self._cache.communities[community_name]

        if community is None and not optional:
            if community_name is CTX_DEFAULT:
                raise NotInCommunity()

            raise NotFoundByName(Concept.COMMUNITY, community_name)

        return community

    def member(
        self,
        user_lookup: UserCreationDataT | CTX_DEFAULT,
        community_name: CommunityNameStr | CTX_DEFAULT,
    ) -> MemberEntity:
        key = (user_lookup if user_lookup is CTX_DEFAULT else user_lookup.user_id, community_name)

        if user_lookup not in self._cache.members:
            self._cache.members[key] = self._get_member(
                self, user_lookup, community_name
            )

        member = self._cache.members[key]

        return member

    @t.overload
    def user_and_member(self, user_lookup: UserCreationDataT | CTX_DEFAULT, community_name: CommunityNameStr | CTX_DEFAULT, *, optional: t.Literal[True]) -> tuple[UserEntity, MemberEntity]:
        pass

    @t.overload
    def user_and_member(self, user_lookup: UserCreationDataT | CTX_DEFAULT, community_name: CommunityNameStr | CTX_DEFAULT, *, optional: t.Literal[False] = False) -> tuple[UserEntity, MemberEntity]:
        pass

    def user_and_member(self, user_lookup: UserCreationDataT | CTX_DEFAULT, community_name: CommunityNameStr | CTX_DEFAULT, *, optional: bool = False) -> tuple[UserEntity, MemberEntity]:
        user = self.user(user_lookup)
        return user, self.member(user, community_name)
    
    @t.overload
    def list(
        self,
        user_lookup: UserCreationDataT | CTX_DEFAULT,
        community_name: CommunityNameStr | CTX_DEFAULT,
        list_name: ListNameStr | CTX_DEFAULT,
        *,
        optional: t.Literal[False] = False,
    ) -> ListEntity: ...

    @t.overload
    def list(
        self,
        user_lookup: UserCreationDataT | CTX_DEFAULT,
        community_name: CommunityNameStr | CTX_DEFAULT,
        list_name: ListNameStr | CTX_DEFAULT,
        *,
        optional: t.Literal[True],
    ) -> ListEntity | None: ...

    def list(
        self,
        user_lookup: UserCreationDataT | CTX_DEFAULT,
        community_name: CommunityNameStr | CTX_DEFAULT,
        list_name: ListNameStr | CTX_DEFAULT,
        *,
        optional: bool = False,
    ) -> ListEntity | None:
        key = (user_lookup if user_lookup is CTX_DEFAULT else user_lookup.user_id, community_name, list_name)

        if list_name not in self._cache.lists:
            self._cache.lists[key] = self._get_list(self, user_lookup, community_name, list_name)

        list = self._cache.lists[key]

        if list is None and not optional:
            raise NoDefaultSelectedList(self.community(CTX_DEFAULT))

        return list


# Information for the API@dataclass(frozen=True, slots=True)
class ApiServiceContext:
    @dataclass(frozen=True, slots=True)
    class _Cache:
        users: dict[
            UserID | CTX_DEFAULT,
            UserEntity | None,
        ] = field(init=False, default_factory=dict)
        communities: dict[
            CommunityNameStr,
            CommunityEntity | None,
        ] = field(init=False, default_factory=dict)

        members: dict[
            tuple[UserID | CTX_DEFAULT, CommunityNameStr],
            MemberEntity | None,
        ] = field(init=False, default_factory=dict)

        lists: dict[
            tuple[CommunityNameStr, ListNameStr],
            ListEntity | None,
        ] = field(init=False, default_factory=dict)

    _user: UserEntity

    _get_user: t.Callable[[ApiServiceContext, UserID], UserEntity | None]
    _get_community: t.Callable[
        [ApiServiceContext, CommunityNameStr],
        CommunityEntity | None,
    ]
    _get_member: t.Callable[
        [ApiServiceContext, UserID | CTX_DEFAULT, CommunityNameStr],
        MemberEntity | None,
    ]
    _get_list: t.Callable[
        [ApiServiceContext, CommunityNameStr, ListNameStr],
        ListEntity | None,
    ]

    _cache: _Cache = field(default_factory=_Cache)

    @t.overload
    def user(self, user_lookup: UserCreationDataT | CTX_DEFAULT | UserID, *, optional: t.Literal[True]) -> UserEntity | None:
        pass

    @t.overload
    def user(self, user_lookup: UserCreationDataT | CTX_DEFAULT | UserID, *, optional: t.Literal[False] = False) -> UserEntity:
        pass

    def user(self, user_lookup: UserCreationDataT | CTX_DEFAULT | UserID, *, optional: bool = False) -> UserEntity | None:
        if user_lookup is CTX_DEFAULT:
            return self._user

        key = user_lookup if isinstance(user_lookup, int) else user_lookup.user_id

        if key not in self._cache.users:
            self._cache.users[key] = self._get_user(self, key)

        user = self._cache.users[key]

        if user is None and not optional:
            raise NotFoundByIdExpected(UserEntity, key)
        
        return user
    
    @t.overload
    def community(
        self,
        community_name: CommunityNameStr,
        *,
        optional: t.Literal[True],
    ) -> CommunityEntity | None: ...

    @t.overload
    def community(
        self,
        community_name: CommunityNameStr,
        *,
        optional: t.Literal[False] = False,
    ) -> CommunityEntity: ...

    def community(
        self,
        community_name: CommunityNameStr,
        *,
        optional: bool = False,
    ) -> CommunityEntity | None:
        if community_name not in self._cache.communities:
            self._cache.communities[community_name] = self._get_community(
                self,
                community_name,
            )

        entity = self._cache.communities[community_name]

        if entity is None and not optional:
            raise NotFoundByName(Concept.COMMUNITY, community_name)

        return entity

    @t.overload
    def member(
        self,
        user_lookup: UserCreationDataT | UserID,
        community_name: CommunityNameStr,
        *,
        optional: t.Literal[True],
    ) -> MemberEntity | None: ...

    @t.overload
    def member(
        self,
        user_lookup: UserCreationDataT | UserID,
        community_name: CommunityNameStr,
        *,
        optional: t.Literal[False] = False,
    ) -> MemberEntity: ...

    def member(
        self,
        user_lookup: UserCreationDataT | UserID,
        community_name: CommunityNameStr,
        *,
        optional: bool = False,
    ) -> MemberEntity | None:
        key = (user_lookup if isinstance(user_lookup, int) else user_lookup.user_id, community_name)

        if user_lookup not in self._cache.members:
            self._cache.members[key] = self._get_member(
                self,
                key[0],
                community_name,
            )

        entity = self._cache.members[key]

        if entity is None and not optional:
            raise NotFoundByIdExpected(UserEntity, key[0])

        return entity

    @t.overload
    def user_and_member(self, user_lookup: UserID | UserCreationDataT | CTX_DEFAULT, community_name: CommunityNameStr, *, optional: t.Literal[True]) -> tuple[UserEntity , MemberEntity] | None:
        pass

    @t.overload
    def user_and_member(self, user_lookup: UserID | UserCreationDataT | CTX_DEFAULT, community_name: CommunityNameStr, *, optional: t.Literal[False] = False) -> tuple[UserEntity , MemberEntity]:
        pass

    def user_and_member(self, user_lookup: UserID | UserCreationDataT | CTX_DEFAULT, community_name: CommunityNameStr, *, optional: bool = False) -> tuple[UserEntity , MemberEntity] | None:
        user = self.user(user_lookup, optional=optional)

        if user is None:
            return None
        
        return user, self.member(user, community_name)

    @t.overload
    def list(
        self,
        user_lookup: t.Any,  # Not needed but here so API is consistent
        community_name: CommunityNameStr,
        list_name: ListNameStr,
        *,
        optional: t.Literal[True],
    ) -> ListEntity | None: ...

    @t.overload
    def list(
        self,
        user_lookup: t.Any,  # Not needed but here so API is consistent
        community_name: CommunityNameStr,
        list_name: ListNameStr,
        *,
        optional: t.Literal[False] = False,
    ) -> ListEntity: ...

    def list(
        self,
        user_lookup: t.Any,  # Not needed but here so API is consistent
        community_name: CommunityNameStr,
        list_name: ListNameStr,
        *,
        optional: bool = False,
    ) -> ListEntity | None:
        del user_lookup

        key = (community_name, list_name)

        if key not in self._cache.lists:
            self._cache.lists[key] = self._get_list(
                self,
                community_name,
                list_name,
            )

        entity = self._cache.lists[key]

        if entity is None and not optional:
            raise NotFoundByName(Concept.LIST, list_name)

        return entity

class UserServiceContextT[UserLookupT: (UserCreationDataT | CTX_DEFAULT, UserID | UserCreationDataT) = UserID | UserCreationDataT](t.Protocol):
    @t.overload
    def user(self, user_lookup: UserLookupT | CTX_DEFAULT, *, optional: t.Literal[True]) -> UserEntity | None: ...

    @t.overload
    def user(self, user_lookup: UserLookupT | CTX_DEFAULT, *, optional: t.Literal[False] = False) -> UserEntity: ...

class CommunityServiceContextT[
    CommunityDefaultT: (CTX_DEFAULT, t.Never) = t.Never,
](t.Protocol):
    @t.overload
    def community(
        self,
        community_name: CommunityNameStr | CommunityDefaultT,
        *,
        optional: t.Literal[False] = False,
    ) -> CommunityEntity: ...

    @t.overload
    def community(
        self,
        community_name: CommunityNameStr | CommunityDefaultT,
        *,
        optional: t.Literal[True],
    ) -> CommunityEntity | None: ...


class MemberServiceContextT[
    UserLookupT: (UserCreationDataT | CTX_DEFAULT, UserID | UserCreationDataT) = UserID | UserCreationDataT,
    CommunityDefaultT: (CTX_DEFAULT, t.Never) = t.Never,
](t.Protocol):
    @t.overload
    def member(
        self,
        user_lookup: UserLookupT,
        community_name: CommunityNameStr | CommunityDefaultT,
        *,
        optional: t.Literal[False] = False,
    ) -> MemberEntity: ...

    @t.overload
    def member(
        self,
        user_lookup: UserLookupT,
        community_name: CommunityNameStr | CommunityDefaultT,
        *,
        optional: t.Literal[True],
    ) -> MemberEntity | None: ...


class ListServiceContextT[
    UserLookupT: (UserCreationDataT | CTX_DEFAULT, UserID | UserCreationDataT) = UserID | UserCreationDataT,
    CommunityDefaultT: (CTX_DEFAULT, t.Never) = t.Never,
    ListDefaultT: (CTX_DEFAULT, t.Never) = t.Never,
](t.Protocol):
    @t.overload
    def list(
        self,
        user_lookup: UserLookupT,
        community_name: CommunityNameStr | CommunityDefaultT,
        list_name: ListNameStr | ListDefaultT,
        *,
        optional: t.Literal[False] = False,
    ) -> ListEntity: ...

    @t.overload
    def list(
        self,
        user_lookup: UserLookupT,
        community_name: CommunityNameStr | CommunityDefaultT,
        list_name: ListNameStr | ListDefaultT,
        *,
        optional: t.Literal[True],
    ) -> ListEntity | None: ...


class UserMemberServiceContextT[
    UserLookupT: (UserCreationDataT | CTX_DEFAULT, UserID | UserCreationDataT) = UserID | UserCreationDataT,
    CommunityDefaultT: (CTX_DEFAULT, t.Never) = t.Never,
](
    UserServiceContextT[UserLookupT],
    MemberServiceContextT[UserLookupT, CommunityDefaultT],
    t.Protocol,
):
    @t.overload
    def user_and_member(self, user_lookup: CTX_DEFAULT | UserLookupT, community_name: CommunityNameStr | CommunityDefaultT, *, optional: t.Literal[True]) -> tuple[UserEntity , MemberEntity] | None:
        ...

    @t.overload
    def user_and_member(self, user_lookup: CTX_DEFAULT | UserLookupT, community_name: CommunityNameStr | CommunityDefaultT, *, optional: t.Literal[False] = False) -> tuple[UserEntity , MemberEntity]:
        ...