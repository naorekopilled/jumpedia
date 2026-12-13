import typing as t
from dataclasses import dataclass

from jumpedia.dc.service.dtos.community import (
    CommunityInfo,
    CommunitySummary,
    PreparedDeleteCommunity,
)
from jumpedia.dc.service.dtos.member import MemberCreationData
from jumpedia.shared.domain.entities.community import CommunityEntity
from jumpedia.shared.domain.entities.list import ListEntity
from jumpedia.shared.domain.enums.rank import CommunityRank, MetaRank
from jumpedia.shared.domain.errors.business import (
    ServerAlreadyConnectedToACommunity,
    SynAlreadyTaken,
)
from jumpedia.shared.domain.sentinels.default import CTX_DEFAULT
from jumpedia.shared.domain.value_objects.community import (
    CommunityLimits,
    CommunityNameStr,
)
from jumpedia.shared.domain.value_objects.list import ListNameStr
from jumpedia.shared.domain.value_objects.member import SameUserAndMember
from jumpedia.shared.infrastructure.repository.dtos.community import CommunityInsert
from jumpedia.shared.service.ctx.protocols import GenericServiceContextT
from jumpedia.shared.service.ctx.types import (
    AnyServiceContextT,
    GenericCommunityLookupT,
    NoDefaultGenericListLookupT,
    NoDefaultGenericUserLookupT,
)
lazy from jumpedia.dc.service.services.internal.permission import (
    PermissionService,
)
lazy from jumpedia.dc.service.services.list import ListService
lazy from jumpedia.dc.service.services.member import MemberExistenceService
lazy from jumpedia.shared.infrastructure.repository.repositories.community import (
    CommunityRepository,
)
lazy from jumpedia.shared.infrastructure.repository.repositories.list import (
    ListRepository,
)
lazy from jumpedia.shared.infrastructure.repository.repositories.member import (
    MemberRepository,
)
lazy from jumpedia.shared.infrastructure.repository.repositories.server import (
    ServerRepository,
)
lazy from jumpedia.shared.infrastructure.repository.repositories.task import (
    TaskRepository,
)


@dataclass(frozen=True, slots=True, eq=False)
class CommunityService[
    CtxUserLookupT,
    CtxCommunityLookupT,
    CtxListLookupT,
]:
    _ctx: GenericServiceContextT[
        CtxUserLookupT,
        CtxCommunityLookupT,
        CtxListLookupT,
    ]

    _community_repository: CommunityRepository
    _server_repository: ServerRepository

    _list_service: ListService[
        CtxUserLookupT,
        CtxCommunityLookupT,
        CtxListLookupT,
    ]
    _member_existence_service: MemberExistenceService
    _permission_service: PermissionService

    def create(
        self,
        name: CommunityNameStr,
        owner: NoDefaultGenericUserLookupT[CtxUserLookupT],
        limits: CommunityLimits,
    ) -> CommunityEntity:
        self._permission_service.ensure_meta_rank(
            self._ctx.user(CTX_DEFAULT), MetaRank.ADMINISTRATOR
        )

        existing = self._ctx.community(name, optional=True)

        if existing is not None:
            raise SynAlreadyTaken(existing, name, False, False)

        del existing

        ctx = t.cast(AnyServiceContextT, self._ctx)

        match ctx:
            case ApiServiceContext():
                community = self._community_repository.create(
                    CommunityInsert(name, limits)
                )

            case DiscordServiceContext():
                existing = ctx.community(CTX_DEFAULT, optional=True)

                if existing is not None:
                    raise ServerAlreadyConnectedToACommunity(ctx._server_id, existing)

                del existing

                community = self._community_repository.create(
                    CommunityInsert(name, limits)
                )

                self._server_repository.link(community, ctx._server_id)

            case _:
                t.assert_never(ctx)

        owner = self._ctx.user(owner)

        self._member_existence_service.get_or_create(
            MemberCreationData(
                owner.user_id, community.community_id, CommunityRank.OWNER, None
            ),
            overwrite_community_rank=True,
            overwrite_selected_list=True,
        )

        default_selected_list_id = self._list_service.create(
            community.name, ListNameStr("Main")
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
        community_lookup: GenericCommunityLookupT[CtxCommunityLookupT],
        list_lookup: NoDefaultGenericListLookupT[CtxListLookupT],
    ) -> tuple[CommunityEntity, ListEntity]:
        pass

    @t.overload
    def edit_default_selected_list(
        self,
        community_lookup: GenericCommunityLookupT[CtxCommunityLookupT],
        list_lookup: None,
    ) -> tuple[CommunityEntity, None]:
        pass

    def edit_default_selected_list(
        self,
        community_lookup: GenericCommunityLookupT[CtxCommunityLookupT],
        list_lookup: NoDefaultGenericListLookupT[CtxListLookupT] | None,
    ) -> tuple[CommunityEntity, ListEntity | None]:
        actor_user, community, actor_member = self._ctx.user_community_member(
            CTX_DEFAULT, community_lookup
        )

        self._permission_service.ensure_community_rank(
            SameUserAndMember(actor_user, actor_member), CommunityRank.ADMINISTRATOR
        )

        lst = (
            None
            if list_lookup is None
            else self._ctx.list(community, actor_member, list_lookup)
        )

        self._community_repository.update_default_selected_list_id(
            community.community_id, None if lst is None else lst.list_id
        )

        return community, lst


@dataclass(frozen=True, slots=True, eq=False)
class CommunityPrepareService[
    CtxUserLookupT,
    CtxCommunityLookupT,
    CtxListLookupT,
]:
    _ctx: GenericServiceContextT[
        CtxUserLookupT,
        CtxCommunityLookupT,
        CtxListLookupT,
    ]

    _permission_service: PermissionService

    def delete(
        self, community_lookup: GenericCommunityLookupT[CtxCommunityLookupT]
    ) -> tuple[PreparedDeleteCommunity, CommunityEntity]:
        actor_user, community, actor_member = self._ctx.user_community_member(
            CTX_DEFAULT, community_lookup
        )

        self._permission_service.ensure_community_rank(
            SameUserAndMember(actor_user, actor_member), CommunityRank.OWNER
        )

        return PreparedDeleteCommunity(community.community_id), community


@dataclass(frozen=True, slots=True, eq=False)
class CommunityQueryService[
    CtxUserLookupT,
    CtxCommunityLookupT,
    CtxListLookupT,
]:
    _ctx: GenericServiceContextT[
        CtxUserLookupT,
        CtxCommunityLookupT,
        CtxListLookupT,
    ]

    _community_repository: CommunityRepository
    _list_repository: ListRepository
    _member_repository: MemberRepository
    _task_repository: TaskRepository

    def get_info(
        self, community_lookup: GenericCommunityLookupT[CtxCommunityLookupT]
    ) -> CommunityInfo:
        community = self._ctx.community(community_lookup)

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
