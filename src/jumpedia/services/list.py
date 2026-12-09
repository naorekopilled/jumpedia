import typing as t
from dataclasses import dataclass

from jumpedia.domain.entities.community import CommunityEntity
from jumpedia.domain.entities.list import ListEntity
from jumpedia.domain.entities.member import MemberEntity
from jumpedia.domain.enums.attribute import AttributeKind, AttributeType
from jumpedia.domain.enums.concept import Concept
from jumpedia.domain.enums.rank import CommunityRank
from jumpedia.domain.errors.business import (
    CountLimitReached,
    NotFoundByName,
    SynAlreadyTaken,
)
from jumpedia.domain.sentinels.default import CTX_DEFAULT
from jumpedia.domain.value_objects.attribute import KindedAttributeDefaultProperties
from jumpedia.domain.value_objects.list import ListNameStr
from jumpedia.repositories.dtos.attribute import AttributeInsert
from jumpedia.repositories.dtos.list import ListInsert
from jumpedia.services.contexts.typing import (
    GenericCommunityNameT,
    GenericListNameT,
    GenericServiceContextT,
    NoDefaultGenericListNameT,
)
lazy from jumpedia.repositories.attribute import AttributeRepository
lazy from jumpedia.repositories.list import ListRepository
lazy from jumpedia.repositories.task import TaskRepository
lazy from jumpedia.services.dtos.list import ListInfo, ListSummary, PreparedDeleteList
lazy from jumpedia.services.internal.permission import PermissionService


@dataclass(frozen=True, slots=True, eq=False)
class ListService[
    CtxUserLookupT,
    CtxCommunityNameT,
    CtxListNameT,
]:
    _ctx: GenericServiceContextT[
        CtxUserLookupT,
        CtxCommunityNameT,
        CtxListNameT,
    ]

    _attribute_repository: AttributeRepository
    _list_repository: ListRepository

    _permission_service: PermissionService

    def create(
        self,
        community_name: GenericCommunityNameT[CtxCommunityNameT],
        name: ListNameStr,
    ) -> ListEntity:
        actor_user, community, actor_member = self._ctx.user_community_member(
            CTX_DEFAULT, community_name
        )

        self._permission_service.ensure_community_rank(
            actor_user, actor_member, CommunityRank.ADMINISTRATOR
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
        community_name: GenericCommunityNameT[CtxCommunityNameT],
        current_name: NoDefaultGenericListNameT[CtxListNameT],
        new_name: ListNameStr,
    ) -> ListNameStr:
        actor_user, community, actor_member, lst = self._ctx.user_community_member_list(
            CTX_DEFAULT, community_name, current_name
        )

        self._permission_service.ensure_community_rank(
            actor_user, actor_member, CommunityRank.ADMINISTRATOR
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
    CtxCommunityNameT,
    CtxListNameT,
]:
    _ctx: GenericServiceContextT[
        CtxUserLookupT,
        CtxCommunityNameT,
        CtxListNameT,
    ]
    _permission_service: PermissionService

    def delete(
        self,
        community_name: GenericCommunityNameT[CtxCommunityNameT],
        name: NoDefaultGenericListNameT[CtxListNameT],
    ) -> tuple[PreparedDeleteList, CommunityEntity, ListEntity]:
        actor_user, community, actor_member, lst = self._ctx.user_community_member_list(
            CTX_DEFAULT, community_name, name
        )

        self._permission_service.ensure_community_rank(
            actor_user, actor_member, CommunityRank.ADMINISTRATOR
        )

        return PreparedDeleteList(lst.list_id), community, lst


@dataclass(frozen=True, slots=True, eq=False)
class ListQueryService[
    CtxUserLookupT,
    CtxCommunityNameT,
    CtxListNameT,
]:
    _ctx: GenericServiceContextT[
        CtxUserLookupT,
        CtxCommunityNameT,
        CtxListNameT,
    ]

    _attribute_repository: AttributeRepository
    _list_repository: ListRepository
    _task_repository: TaskRepository

    def get_info(
        self,
        community_name: GenericCommunityNameT[CtxCommunityNameT],
        name: GenericListNameT[CtxListNameT],
    ) -> ListInfo:
        _, community, _, lst = self._ctx.user_community_member_list(
            CTX_DEFAULT, community_name, name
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
        self, community_name: GenericCommunityNameT[CtxCommunityNameT]
    ) -> tuple[ListSummary, ...]:
        community = self._ctx.community(community_name)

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
    CtxCommunityNameT,
    CtxListNameT,
]:
    _ctx: GenericServiceContextT[
        CtxUserLookupT,
        CtxCommunityNameT,
        CtxListNameT,
    ]

    _list_repository: ListRepository

    def get_many(
        self,
        community: CommunityEntity,
        actor_member: MemberEntity,
        list_names: t.Collection[GenericListNameT[CtxListNameT]],
    ) -> dict[GenericListNameT[CtxListNameT], ListEntity]:
        """Every named list in one query. A name without a list is left out, so the
        line naming it can fail with `get_named_or_raise`.
        """

        res: dict[GenericListNameT[CtxListNameT], ListEntity] = {}

        for lst in list_names:
            if not isinstance(lst, ListNameStr):
                res[lst] = self._ctx.list(community, actor_member, lst)

        list_name_to_entity = self._list_repository.get_by_community_and_names(
            community.community_id,
            tuple(name for name in list_names if isinstance(name, ListNameStr)),
        )

        res.update(list_name_to_entity.items())

        return res

    def get_named_or_raise[T: NoDefaultGenericListNameT[CtxListNameT]](
        self,
        lists: t.Mapping[T, ListEntity],
        list_name: T,
    ) -> ListEntity:
        lst = lists.get(list_name)

        if lst is None:
            assert isinstance(list_name, ListNameStr)

            raise NotFoundByName(Concept.LIST, list_name)

        return lst
