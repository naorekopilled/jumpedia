import typing as t
from dataclasses import dataclass

from jumpedia.domain.entities.community import CommunityEntity
from jumpedia.domain.entities.list import ListEntity
from jumpedia.domain.entities.member import MemberEntity
from jumpedia.domain.enums.concept import Concept
from jumpedia.domain.enums.rank import CommunityRank, MetaRank
from jumpedia.domain.errors.business import (
    NotFoundByName,
    NotInCommunity,
    ServerAlreadyConnectedToACommunity,
    SynAlreadyTaken,
)
from jumpedia.domain.sentinels.default import CTX_DEFAULT
from jumpedia.domain.value_objects.community import CommunityLimits, CommunityNameStr
from jumpedia.domain.value_objects.list import ListNameStr

lazy from jumpedia.repositories.community import CommunityRepository
from jumpedia.repositories.dtos.community import CommunityInsert
from jumpedia.repositories.dtos.member import MemberInsert
from jumpedia.repositories.dtos.user import UserInsert

lazy from jumpedia.repositories.list import ListRepository
lazy from jumpedia.repositories.member import MemberRepository
lazy from jumpedia.repositories.server import ServerRepository
lazy from jumpedia.repositories.task import TaskRepository
lazy from jumpedia.services.contexts import (
    AnyServiceContextT,
    ApiServiceContext,
    GenericServiceContextT,
    DiscordServiceContext,
)
from jumpedia.services.dtos.community import (
    CommunityInfo,
    CommunitySummary,
    PreparedDeleteCommunity,
)
from jumpedia.services.dtos.member import BasicMemberData, MemberData
from jumpedia.services.dtos.user import BasicUserData, UserData

lazy from jumpedia.services.internal.permission import PermissionService
lazy from jumpedia.services.list import ListAccessService, ListService
lazy from jumpedia.services.member import MemberAccessService, MemberExistenceService
from jumpedia.services.user import UserExistenceService


@dataclass(frozen=True, slots=True, eq=False)
class CommunityService[CommunityDefaultT: (CTX_DEFAULT, t.Never) = t.Never]:
    _ctx: AnyServiceContextT

    _community_repository: CommunityRepository
    _server_repository: ServerRepository

    _list_access_service: (
        ListAccessService[CommunityDefaultT, CTX_DEFAULT]
        | ListAccessService[CommunityDefaultT, t.Never]
    )
    _list_service: (
        ListService[CommunityDefaultT, CTX_DEFAULT]
        | ListService[CommunityDefaultT, t.Never]
    )
    _member_access_service: MemberAccessService
    _member_existence_service: MemberExistenceService
    _permission_service: PermissionService
    _user_existence_service: UserExistenceService

    def create(
        self,
        name: CommunityNameStr,
        owner: BasicUserData,
        limits: CommunityLimits,
    ) -> CommunityEntity:
        self._permission_service.ensure_meta_rank(MetaRank.ADMINISTRATOR)

        existing = self._community_repository.get_by_name(name)

        if existing is not None:
            raise SynAlreadyTaken(existing, name, False, False)

        del existing

        match self._ctx:
            case ApiServiceContext():
                community = self._community_repository.create(
                    CommunityInsert(name, limits)
                )

            case DiscordServiceContext() as ctx:
                existing = self._ctx.community(optional=True)

                if existing is not None:
                    raise ServerAlreadyConnectedToACommunity(ctx._server_id, existing)

                del existing

                community = self._community_repository.create(
                    CommunityInsert(name, limits)
                )

                self._server_repository.link(community, self._ctx._server_id)

            case _:
                t.assert_never(self._ctx)

        self._member_existence_service.get_or_create(
            MemberData(
                owner,
                community.community_id,
                CommunityRank.OWNER,
                None,
            ),
            overwrite_rank=True,
            overwrite_selected_list=True,
        )

        default_selected_list_id = self._list_service.create(
            ListNameStr("Main")
        ).list_id

        self._community_repository.update_default_selected_list_id(
            community.community_id, default_selected_list_id
        )

        return community

    def delete(self, prepared: PreparedDeleteCommunity) -> None:
        self._community_repository.delete(prepared.community_id)

    @t.overload
    def edit_default_selected_list(
        self,
        community_name: CommunityNameStr | CommunityDefaultT,
        list_name: ListNameStr,
    ) -> tuple[CommunityEntity, ListEntity]:
        pass

    @t.overload
    def edit_default_selected_list(
        self, community_name: CommunityNameStr | CommunityDefaultT, list_name: None
    ) -> tuple[CommunityEntity, None]:
        pass

    def edit_default_selected_list(
        self,
        community_name: CommunityNameStr | CommunityDefaultT,
        list_name: ListNameStr | None,
    ) -> tuple[CommunityEntity, ListEntity | None]:
        self._permission_service.ensure_community_rank(CommunityRank.ADMINISTRATOR)

        community: CommunityEntity
        lst: ListEntity | None

        if list_name is None:
            community = self._ctx.community()
            lst = None
        else:
            community, lst = self._list_access_service.get_convenient(
                community_name, list_name
            )

        self._community_repository.update_default_selected_list_id(
            community.community_id, None if lst is None else lst.list_id
        )

        return community, lst


@dataclass(frozen=True, slots=True, eq=False)
class CommunityPrepareService:
    _ctx: AnyServiceContextT

    _permission_service: PermissionService

    def delete(self) -> tuple[PreparedDeleteCommunity, CommunityEntity]:
        self._permission_service.ensure_community_rank(CommunityRank.OWNER)

        community = self._ctx.community()

        return PreparedDeleteCommunity(community.community_id), community


@dataclass(frozen=True, slots=True, eq=False)
class CommunityQueryService[CommunityDefaultT: (CTX_DEFAULT, t.Never) = t.Never]:
    _ctx: GenericServiceContextT[CommunityDefaultT]

    _community_repository: CommunityRepository
    _list_repository: ListRepository
    _member_repository: MemberRepository
    _task_repository: TaskRepository

    def get_info(
        self, community_name: CommunityNameStr | CommunityDefaultT
    ) -> CommunityInfo:
        community = self._ctx.community(community_name)

        members = self._member_repository.get_all_by_community_id(
            community.community_id
        )
        lists = self._list_repository.get_all_by_community(community.community_id)
        task_count = self._task_repository.count_by_community(community.community_id)

        default_selected_list: ListEntity | None = None

        if community.default_selected_list_id is not None:
            for lst in lists:
                if lst.list_id == community.default_selected_list_id:
                    default_selected_list = lst
                    break

        return CommunityInfo(
            community,
            default_selected_list,
            tuple(members),
            tuple(lists),
            task_count,
        )

    def get_summaries(self) -> tuple[CommunitySummary, ...]:
        id_to_community = {
            community.community_id: community
            for community in self._community_repository.get_all()
        }

        member_count = self._member_repository.count_grouped_by_community_id()
        list_counts = self._list_repository.count_grouped_by_community_id()
        task_counts = self._task_repository.count_grouped_by_community_id()

        return tuple(
            CommunitySummary(
                community.name,
                community.created_at,
                member_count.get(id, 0),
                list_counts.get(id, 0),
                task_counts.get(id, 0),
            )
            for id, community in id_to_community.items()
        )
