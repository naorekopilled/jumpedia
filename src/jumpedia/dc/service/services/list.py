import typing as t
from dataclasses import dataclass

from jumpedia.shared.domain.entities.community import CommunityEntity
from jumpedia.shared.domain.entities.list import ListEntity
from jumpedia.shared.domain.enums.attribute import AttributeKind, AttributeType
from jumpedia.shared.domain.enums.concept import Concept
from jumpedia.shared.domain.enums.rank import CommunityRank
from jumpedia.shared.domain.errors.business import (
    CountLimitReached,
    NotFoundByName,
    SynAlreadyTaken,
)
from jumpedia.shared.domain.sentinels.default import CTX_DEFAULT
from jumpedia.shared.domain.typing.member import ActorMemberEntity
from jumpedia.shared.domain.value_objects.attribute import KindedAttributeDefaultProperties
from jumpedia.shared.domain.value_objects.list import ListNameStr
from jumpedia.shared.domain.value_objects.member import SameUserAndMember
from jumpedia.shared.service.ctx.protocols import GenericServiceContextT
from jumpedia.shared.service.ctx.types import GenericCommunityLookupT, GenericListLookupT, NoDefaultGenericListLookupT
from jumpedia.shared.infrastructure.repository.dtos.attribute import AttributeInsert
from jumpedia.shared.infrastructure.repository.dtos.list import ListInsert
lazy from jumpedia.dc.service.dtos.list import (
    ListInfo,
    ListSummary,
    PreparedDeleteList,
)
lazy from jumpedia.dc.service.services.internal.permission import (
    PermissionService,
)
lazy from jumpedia.shared.infrastructure.repository.repositories.attribute import AttributeRepository
lazy from jumpedia.shared.infrastructure.repository.repositories.list import ListRepository
lazy from jumpedia.shared.infrastructure.repository.repositories.task import TaskRepository


@dataclass(frozen=True, slots=True, eq=False)
class ListService[
    CtxUserLookupT,
    CtxCommunityLookupT,
    CtxListLookupT,
]:
    _ctx: GenericServiceContextT[
        CtxUserLookupT,
        CtxCommunityLookupT,
        CtxListLookupT,
    ]

    _attribute_repository: AttributeRepository
    _list_repository: ListRepository

    _permission_service: PermissionService

    def create(
        self,
        community_lookup: GenericCommunityLookupT[CtxCommunityLookupT],
        name: ListNameStr,
    ) -> ListEntity:
        actor_user, community, actor_member = self._ctx.user_community_member(
            CTX_DEFAULT, community_lookup
        )

        self._permission_service.ensure_community_rank(
            SameUserAndMember(actor_user, actor_member), CommunityRank.ADMINISTRATOR
        )

        list_count = self._list_repository.count_by_community(community.community_id)

        if list_count >= community.limits.community_list_count_max:
            raise CountLimitReached(
                Concept.LIST, community.limits.community_list_count_max
            )

        existing = self._list_repository.get_by_community_id_and_name(
            community.community_id, name
        )

        if existing is not None:
            raise SynAlreadyTaken(existing, name, False, False)

        del existing

        lst = self._list_repository.create(ListInsert(community.community_id, name))

        # Create kinded attributes
        for attr in KindedAttributeDefaultProperties.DEFAULTS:
            self._attribute_repository.create(
                AttributeInsert(
                    lst.list_id,
                    attr.name,
                    attr.kind.type,
                    attr.kind,
                    attr.field_config,
                    attr.position,
                )
            )

        return lst

    def delete(self, prepared: PreparedDeleteList) -> None:
        self._list_repository.delete(prepared.list_id)

    def edit_name(
        self,
        community_lookup: GenericCommunityLookupT[CtxCommunityLookupT],
        current_name: NoDefaultGenericListLookupT[CtxListLookupT],
        new_name: ListNameStr,
    ) -> ListNameStr:
        actor_user, community, actor_member, lst = self._ctx.user_community_member_list(
            CTX_DEFAULT, community_lookup, current_name
        )

        self._permission_service.ensure_community_rank(
            SameUserAndMember(actor_user, actor_member), CommunityRank.ADMINISTRATOR
        )

        existing = self._ctx.list(community, actor_member, new_name, optional=True)

        if existing is not None:
            raise SynAlreadyTaken(existing, lst.name, False, False)

        del existing

        self._list_repository.update(ListEntity(lst.key, lst.community_id, new_name))

        return lst.name


@dataclass(frozen=True, slots=True, eq=False)
class ListPrepareService[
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
        self,
        community_lookup: GenericCommunityLookupT[CtxCommunityLookupT],
        name: NoDefaultGenericListLookupT[CtxListLookupT],
    ) -> tuple[PreparedDeleteList, CommunityEntity, ListEntity]:
        actor_user, community, actor_member, lst = self._ctx.user_community_member_list(
            CTX_DEFAULT, community_lookup, name
        )

        self._permission_service.ensure_community_rank(
            SameUserAndMember(actor_user, actor_member), CommunityRank.ADMINISTRATOR
        )

        return PreparedDeleteList(lst.list_id), community, lst


@dataclass(frozen=True, slots=True, eq=False)
class ListQueryService[
    CtxUserLookupT,
    CtxCommunityLookupT,
    CtxListLookupT,
]:
    _ctx: GenericServiceContextT[
        CtxUserLookupT,
        CtxCommunityLookupT,
        CtxListLookupT,
    ]

    _attribute_repository: AttributeRepository
    _list_repository: ListRepository
    _task_repository: TaskRepository

    def get_info(
        self,
        community_lookup: GenericCommunityLookupT[CtxCommunityLookupT],
        name: GenericListLookupT[CtxListLookupT],
    ) -> ListInfo:
        _, community, _, lst = self._ctx.user_community_member_list(
            CTX_DEFAULT, community_lookup, name
        )

        attributes = self._attribute_repository.get_all_by_list_id_ordered_by_position(
            lst.list_id, AttributeType.ALL, AttributeKind.ALL
        )
        task_count = self._task_repository.count_by_list(lst.list_id)
        is_default = community.default_selected_list_id == lst.list_id

        return ListInfo(
            lst,
            attributes=tuple(attributes),
            task_count=task_count,
            is_default_selected_list=is_default,
        )

    def get_summaries(
        self, community_lookup: GenericCommunityLookupT[CtxCommunityLookupT]
    ) -> tuple[ListSummary, ...]:
        community = self._ctx.community(community_lookup)

        lists = self._list_repository.get_all_by_community(community.community_id)

        attributes_by_list = (
            self._attribute_repository.get_grouped_by_list_id_ordered_by_position(
                community.community_id
            )
        )

        task_counts = self._task_repository.count_grouped_by_list_id(
            community.community_id,
        )

        default_list_id = community.default_selected_list_id

        return tuple(
            ListSummary(
                name=lst.name,
                attributes=tuple(attributes_by_list.get(lst.list_id, ())),
                task_count=task_counts.get(lst.list_id, 0),
                is_default_selected_list=(lst.list_id == default_list_id),
            )
            for lst in lists
        )


@dataclass(frozen=True, slots=True, eq=False)
class ListAccessService[
    CtxUserLookupT,
    CtxCommunityLookupT,
    CtxListLookupT,
]:
    _ctx: GenericServiceContextT[
        CtxUserLookupT,
        CtxCommunityLookupT,
        CtxListLookupT,
    ]

    _list_repository: ListRepository

    def get_many_strict(
        self,
        community: CommunityEntity,
        actor_member: ActorMemberEntity,
        list_lookups: t.Collection[GenericListLookupT[CtxListLookupT]],
    ) -> dict[GenericListLookupT[CtxListLookupT], ListEntity]:
        """Get every specified list in one query.

        If a list is not found, raise an exception."""

        res: dict[GenericListLookupT[CtxListLookupT], ListEntity] = {}

        list_names_to_query: list[ListNameStr] = []

        for list_lookup in list_lookups:
            if isinstance(list_lookup, ListNameStr):
                list_names_to_query.append(list_lookup)
            else:
                res[list_lookup] = self._ctx.list(community, actor_member, list_lookup)

        del list_lookups

        list_name_to_entity = self._list_repository.get_by_community_and_names(
            community.community_id, list_names_to_query
        )

        for list_lookup in list_names_to_query:
            if list_lookup not in list_name_to_entity:
                raise NotFoundByName(Concept.LIST, list_lookup)

        res.update(list_name_to_entity.items())

        return res
