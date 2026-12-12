import typing as t
from dataclasses import dataclass

from jumpedia.shared.domain.entities.attribute import AttributeEntity
from jumpedia.shared.domain.entities.community import CommunityEntity
from jumpedia.shared.domain.entities.list import ListEntity
from jumpedia.shared.domain.entities.member import MemberEntity
from jumpedia.shared.domain.entities.member_task import MemberTaskEntity
from jumpedia.shared.domain.entities.task import TaskEntity
from jumpedia.shared.domain.entities.user import UserEntity
from jumpedia.shared.domain.enums.attribute import AttributeKind, AttributeType
from jumpedia.shared.domain.enums.concept import Concept
from jumpedia.shared.domain.enums.edit_mode import FieldMappingEditMode
from jumpedia.shared.domain.errors.business import (
    MemberAlreadyHasTask,
    MemberDoesNotHaveTask,
    SynsNotUnique,
)
from jumpedia.shared.domain.sentinels.default import CTX_DEFAULT
from jumpedia.shared.domain.typing.attribute import (
    AnyAttributeTypeT,
    SlotTypeT,
    TaskAttributeTypeT,
    UserAttributeTypeT,
)
from jumpedia.shared.domain.typing.field_mapping import (
    AbstractFieldMappingEntityToStringT,
    FrozenFieldMappingEntityToStrings,
    RawFieldMappingT,
)
from jumpedia.shared.domain.typing.list import ListID
from jumpedia.shared.domain.typing.member import ActorMemberEntity
from jumpedia.shared.domain.typing.task import TaskID
from jumpedia.shared.domain.value_objects.attribute import AttributeSynStr
from jumpedia.shared.domain.value_objects.field_slot import FieldSlotStr
from jumpedia.shared.domain.value_objects.filter import FilterT
from jumpedia.shared.domain.value_objects.index import Index
from jumpedia.shared.domain.value_objects.member import SameUserAndMember
from jumpedia.shared.service.ctx.protocols import GenericServiceContextT
from jumpedia.shared.service.ctx.types import (
    GenericCommunityLookupT,
    GenericListLookupT,
    GenericUserLookupT,
)
from jumpedia.dc.service.dtos.bulk import BulkLine
from jumpedia.dc.service.dtos.member_task import (
    MemberTaskInfo,
    PreparedBulkEditMemberFieldMappings,
    PreparedBulkGiveTasks,
    PreparedBulkTakeTasks,
)
from jumpedia.dc.service.services.internal.bulk import blame
from jumpedia.shared.infrastructure.repository.dtos.member_field_slot import MemberFieldSlotInsert
from jumpedia.shared.infrastructure.repository.dtos.member_task import MemberTaskInsert
lazy from jumpedia.dc.service.services.internal.field_mapping import (
    FieldMappingBuildService,
    FieldMappingService,
)
lazy from jumpedia.dc.service.services.list import ListAccessService
lazy from jumpedia.dc.service.services.member import MemberAccessService
lazy from jumpedia.dc.service.services.task import TaskAccessService
lazy from jumpedia.shared.infrastructure.repository.repositories.attribute import AttributeRepository
lazy from jumpedia.shared.infrastructure.repository.repositories.collection_entry import CollectionEntryRepository
lazy from jumpedia.shared.infrastructure.repository.repositories.member_field_slot import MemberFieldSlotRepository
lazy from jumpedia.shared.infrastructure.repository.repositories.member_task import MemberTaskRepository
lazy from jumpedia.shared.infrastructure.repository.repositories.task import TaskRepository


@dataclass(frozen=True, slots=True, eq=False)
class MemberTaskService[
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
    _collection_entry_repository: CollectionEntryRepository
    _member_field_slot_repository: MemberFieldSlotRepository
    _member_task_repository: MemberTaskRepository

    _field_mapping_build_service: FieldMappingBuildService
    _member_access_service: MemberAccessService
    _task_access_service: TaskAccessService[
        CtxUserLookupT,
        CtxCommunityLookupT,
        CtxListLookupT,
    ]

    def give_to_user(
        self,
        user_lookup: GenericUserLookupT[CtxUserLookupT],
        community_lookup: GenericCommunityLookupT[CtxCommunityLookupT],
        list_lookup: GenericListLookupT[CtxListLookupT],
        task_syn: FieldSlotStr,
        user_field_mapping: RawFieldMappingT,
    ) -> tuple[SameUserAndMember, TaskEntity]:
        _, community, actor_member, lst = self._ctx.user_community_member_list(
            CTX_DEFAULT, community_lookup, list_lookup
        )

        target_user = self._ctx.user(user_lookup)

        del user_lookup

        target_member = self._member_access_service.get_target_member_if_actor_member_is_permitted_to_act_for_others(
            target_user, community
        )

        target_user_member = SameUserAndMember(target_user, target_member)

        del target_user, target_member

        task = self._task_access_service.get_by_list_and_syn_or_raise(lst, task_syn)

        _ensure_not_given(
            target_user_member,
            task,
            self._member_task_repository.get_by_member_id_and_task_id(
                target_user_member.member.member_id, task.task_id
            )
            is not None,
        )

        ATTRIBUTE_TYPES: t.Final = AttributeType.USER.as_set()
        ATTRIBUTE_KINDS: t.Final = AttributeKind.NONE_KINDED

        syn_to_attr = self._attribute_repository.get_syn_to_attribute_by_list_id(
            lst.list_id, ATTRIBUTE_TYPES, ATTRIBUTE_KINDS
        )
        attr_id_to_collection = (
            self._collection_entry_repository.get_grouped_collections_by_list_id(
                lst.list_id, ATTRIBUTE_TYPES, ATTRIBUTE_KINDS
            )
        )

        ufm = self._field_mapping_build_service.build_raw(
            user_field_mapping, syn_to_attr, attr_id_to_collection
        )

        member_task = self._member_task_repository.create(
            MemberTaskInsert(
                target_user_member.member.member_id,
                task.list_id,
                task.task_id,
                actor_member.member_id,
            )
        )

        if ufm:
            inserts: list[MemberFieldSlotInsert] = []

            for attr, field in ufm.items():
                for i, slot in enumerate(field):
                    inserts.append(
                        MemberFieldSlotInsert(
                            member_task.member_task_id,
                            attr.attribute_id,
                            Index(i),
                            slot,
                        )
                    )

            if inserts:
                self._member_field_slot_repository.create_many(inserts)

        return target_user_member, task

    def take_from_user(
        self,
        user_lookup: GenericUserLookupT[CtxUserLookupT],
        community_lookup: GenericCommunityLookupT[CtxCommunityLookupT],
        list_lookup: GenericListLookupT[CtxListLookupT],
        task_syn: FieldSlotStr,
    ) -> tuple[SameUserAndMember, TaskEntity]:
        _, community, _, lst = self._ctx.user_community_member_list(
            CTX_DEFAULT, community_lookup, list_lookup
        )

        target_user = self._ctx.user(user_lookup)

        del user_lookup

        target_member = self._member_access_service.get_target_member_if_actor_member_is_permitted_to_act_for_others(
            target_user,
            community,
        )

        target_user_member = SameUserAndMember(target_user, target_member)

        del target_user, target_member

        task = self._task_access_service.get_by_list_and_syn_or_raise(lst, task_syn)

        member_task = _ensure_given(
            target_user_member,
            self._member_task_repository.get_by_member_id_and_task_id(
                target_user_member.member.member_id, task.task_id
            ),
        )

        self._member_task_repository.delete(member_task.member_task_id)

        return target_user_member, task

    def edit_member_field_mapping(
        self,
        user_lookup: GenericUserLookupT[CtxUserLookupT],
        community_lookup: GenericCommunityLookupT[CtxCommunityLookupT],
        list_lookup: GenericListLookupT[CtxListLookupT],
        task_syn: FieldSlotStr,
        new_member_field_mapping: RawFieldMappingT,
        edit_mode: FieldMappingEditMode,
    ) -> tuple[SameUserAndMember, TaskEntity]:
        _, community, _, lst = self._ctx.user_community_member_list(
            CTX_DEFAULT, community_lookup, list_lookup
        )
        target_user = self._ctx.user(user_lookup)

        target_member = self._member_access_service.get_target_member_if_actor_member_is_permitted_to_act_for_others(
            target_user, community
        )

        target_user_member = SameUserAndMember(target_user, target_member)

        del target_user, target_member

        del user_lookup

        task = self._task_access_service.get_by_list_and_syn_or_raise(lst, task_syn)

        member_task = _ensure_given(
            target_user_member,
            self._member_task_repository.get_by_member_id_and_task_id(
                target_user_member.member.member_id, task.task_id
            ),
        )

        ATTRIBUTE_TYPES: t.Final = AttributeType.USER.as_set()
        ATTRIBUTE_KINDS: t.Final = AttributeKind.NONE_KINDED

        syn_to_attr = self._attribute_repository.get_syn_to_attribute_by_list_id(
            lst.list_id, ATTRIBUTE_TYPES, ATTRIBUTE_KINDS
        )
        attr_id_to_collection = (
            self._collection_entry_repository.get_grouped_collections_by_list_id(
                lst.list_id, ATTRIBUTE_TYPES, ATTRIBUTE_KINDS
            )
        )
        new_mfm = self._field_mapping_build_service.build_edit(
            edit_mode,
            self._field_mapping_build_service.by_attribute(
                self._member_field_slot_repository.get_field_mapping_by_member_id_and_task_id(
                    target_user_member.member.member_id, task.task_id
                ),
                syn_to_attr,
            ),
            new_member_field_mapping,
            syn_to_attr,
            attr_id_to_collection,
        )

        del new_member_field_mapping

        self._member_field_slot_repository.replace_all_by_member_task_id(
            member_task.member_task_id,
            (
                MemberFieldSlotInsert(
                    member_task.member_task_id, attr.attribute_id, Index(i), slot
                )
                for attr, field in new_mfm.items()
                for i, slot in enumerate(field)
            ),
        )

        return target_user_member, task

    # --- Bulk --- #
    # Writes what MemberTaskPrepareService verified, in a few batched calls.

    def bulk_give_to_user(self, prepared: PreparedBulkGiveTasks) -> None:
        member_tasks = self._member_task_repository.create_many(
            MemberTaskInsert(
                prepared.member_id, task.list_id, task.task_id, prepared.given_by_id
            )
            for task, _ in prepared.tasks
        )
        inserts: list[MemberFieldSlotInsert] = []

        for member_task, (_, ufm) in zip(member_tasks, prepared.tasks, strict=True):
            for attr, field in ufm.items():
                for i, slot in enumerate(field):
                    inserts.append(
                        MemberFieldSlotInsert(
                            member_task.member_task_id,
                            attr.attribute_id,
                            Index(i),
                            slot,
                        )
                    )

        if inserts:
            self._member_field_slot_repository.create_many(inserts)

    def bulk_take_from_user(self, prepared: PreparedBulkTakeTasks) -> None:
        self._member_task_repository.delete_many(prepared.member_task_ids)

    def bulk_edit_member_field_mapping(
        self, prepared: PreparedBulkEditMemberFieldMappings
    ) -> None:
        self._member_field_slot_repository.replace_all_by_member_task_ids(
            tuple(
                member_task.member_task_id for member_task, _ in prepared.member_tasks
            ),
            (
                MemberFieldSlotInsert(
                    member_task.member_task_id, attr.attribute_id, Index(i), slot
                )
                for member_task, mfm in prepared.member_tasks
                for attr, field in mfm.items()
                for i, slot in enumerate(field)
            ),
        )


@dataclass(frozen=True, slots=True, eq=False)
class MemberTaskPrepareService[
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
    _collection_entry_repository: CollectionEntryRepository
    _member_field_slot_repository: MemberFieldSlotRepository
    _member_task_repository: MemberTaskRepository
    _task_repository: TaskRepository

    _field_mapping_build_service: FieldMappingBuildService
    _list_access_service: ListAccessService[
        CtxUserLookupT,
        CtxCommunityLookupT,
        CtxListLookupT,
    ]
    _member_access_service: MemberAccessService[
        CtxUserLookupT,
        CtxCommunityLookupT,
        CtxListLookupT,
    ]
    _task_access_service: TaskAccessService[
        CtxUserLookupT,
        CtxCommunityLookupT,
        CtxListLookupT,
    ]

    # --- Bulk --- #
    # Every line is verified before the confirmation, so it is never asked for files
    # that would fail. Each line is verified against the result of the lines before
    # it. All lists named in the files are loaded at once, before the first line.
    # MemberTaskService writes the result once confirmed.

    def bulk_give_to_user(
        self,
        user_lookup: GenericUserLookupT[CtxUserLookupT],
        community_lookup: GenericCommunityLookupT[CtxCommunityLookupT],
        lines: t.Sequence[
            BulkLine[FieldSlotStr, RawFieldMappingT, GenericListLookupT[CtxListLookupT]]
        ],
    ) -> tuple[PreparedBulkGiveTasks, SameUserAndMember]:
        # --- Get Data --- #
        actor_member, target_user_member, lists, list_ids = (
            self._get_target_user_member_and_lists_if_permitted(
                user_lookup, community_lookup, {line.value[2] for line in lines}
            )
        )

        ATTRIBUTE_TYPES: t.Final = AttributeType.USER.as_set()
        ATTRIBUTE_KINDS: t.Final = AttributeKind.NONE_KINDED

        syn_to_task = self._task_repository.get_syn_to_task_by_list_ids(list_ids)
        syn_to_attr = self._attribute_repository.get_syn_to_attribute_by_list_ids(
            list_ids, ATTRIBUTE_TYPES, ATTRIBUTE_KINDS
        )
        attr_id_to_collection = (
            self._collection_entry_repository.get_grouped_collections_by_list_ids(
                list_ids, ATTRIBUTE_TYPES, ATTRIBUTE_KINDS
            )
        )
        owned_task_ids: set[TaskID] = {
            task.task_id
            for task in self._member_task_repository.get_member_tasks_and_tasks_by_list_ids_and_member_id(
                list_ids, target_user_member.member.member_id
            ).values()
        }
        # The tasks of earlier lines
        given_task_ids: set[TaskID] = set()

        verified: list[
            tuple[TaskEntity, FrozenFieldMappingEntityToStrings[UserAttributeTypeT]]
        ] = []

        # --- Verify Every Line --- #
        for line in lines:
            with blame(line):
                task_syn, user_field_mapping, list_lookup = line.value

                lst = lists[list_lookup]
                task = self._task_access_service.get_loaded_by_syn_or_raise(
                    syn_to_task.get(lst.list_id, {}), task_syn
                )

                if task.task_id in given_task_ids:
                    raise SynsNotUnique(Concept.TASK, task_syn)

                _ensure_not_given(
                    target_user_member, task, task.task_id in owned_task_ids
                )

                given_task_ids.add(task.task_id)

                ufm = self._field_mapping_build_service.build_raw(
                    user_field_mapping,
                    syn_to_attr.get(lst.list_id, frozendict()),
                    attr_id_to_collection,
                )

                verified.append((task, ufm))

        return (
            PreparedBulkGiveTasks(
                target_user_member.member.member_id,
                actor_member.member_id,
                tuple(verified),
            ),
            target_user_member,
        )

    def bulk_take_from_user(
        self,
        user_lookup: GenericUserLookupT[CtxUserLookupT],
        community_lookup: GenericCommunityLookupT[CtxCommunityLookupT],
        lines: t.Sequence[BulkLine[FieldSlotStr, GenericListLookupT[CtxListLookupT]]],
    ) -> tuple[PreparedBulkTakeTasks, SameUserAndMember]:
        _, target_user_member, lists, list_ids = (
            self._get_target_user_member_and_lists_if_permitted(
                user_lookup, community_lookup, {line.value[1] for line in lines}
            )
        )

        syn_to_task = self._task_repository.get_syn_to_task_by_list_ids(list_ids)
        task_id_to_member_task: dict[TaskID, MemberTaskEntity] = {
            task.task_id: member_task
            for member_task, task in self._member_task_repository.get_member_tasks_and_tasks_by_list_ids_and_member_id(
                list_ids, target_user_member.member.member_id
            ).items()
        }

        # The tasks of earlier lines
        taken_task_ids: set[TaskID] = set()

        to_delete: list[MemberTaskEntity] = []

        # --- Verify Every Line --- #
        for line in lines:
            with blame(line):
                task_syn, list_lookup = line.value

                lst = lists[list_lookup]
                task = self._task_access_service.get_loaded_by_syn_or_raise(
                    syn_to_task.get(lst.list_id, {}), task_syn
                )

                if task.task_id in taken_task_ids:
                    raise SynsNotUnique(Concept.TASK, task_syn)

                taken_task_ids.add(task.task_id)
                to_delete.append(
                    _ensure_given(
                        target_user_member, task_id_to_member_task.get(task.task_id)
                    )
                )

        return (
            PreparedBulkTakeTasks(
                tuple(member_task.member_task_id for member_task in to_delete)
            ),
            target_user_member,
        )

    def bulk_edit_member_field_mapping(
        self,
        user_lookup: GenericUserLookupT[CtxUserLookupT],
        community_lookup: GenericCommunityLookupT[CtxCommunityLookupT],
        edit_mode: FieldMappingEditMode,
        lines: t.Sequence[
            BulkLine[FieldSlotStr, RawFieldMappingT, GenericListLookupT[CtxListLookupT]]
        ],
    ) -> tuple[PreparedBulkEditMemberFieldMappings, SameUserAndMember]:
        _, target_user_member, lists, list_ids = (
            self._get_target_user_member_and_lists_if_permitted(
                user_lookup, community_lookup, {line.value[2] for line in lines}
            )
        )

        ATTRIBUTE_TYPES: t.Final = AttributeType.USER.as_set()
        ATTRIBUTE_KINDS: t.Final = AttributeKind.NONE_KINDED

        syn_to_task = self._task_repository.get_syn_to_task_by_list_ids(list_ids)
        syn_to_attr = self._attribute_repository.get_syn_to_attribute_by_list_ids(
            list_ids, ATTRIBUTE_TYPES, ATTRIBUTE_KINDS
        )
        attr_id_to_collection = (
            self._collection_entry_repository.get_grouped_collections_by_list_ids(
                list_ids, ATTRIBUTE_TYPES, ATTRIBUTE_KINDS
            )
        )
        task_id_to_member_task: dict[TaskID, MemberTaskEntity] = {
            task.task_id: member_task
            for member_task, task in self._member_task_repository.get_member_tasks_and_tasks_by_list_ids_and_member_id(
                list_ids, target_user_member.member.member_id
            ).items()
        }
        saved_mfm = self._member_field_slot_repository.get_grouped_field_mapping_by_member_id_and_list_ids(
            target_user_member.member.member_id, list_ids
        )

        # A task on more than one line gets the edits of all its lines.
        task_id_to_mfm: dict[
            TaskID, AbstractFieldMappingEntityToStringT[UserAttributeTypeT]
        ] = {}

        edited: dict[TaskID, MemberTaskEntity] = {}

        # --- Verify Every Line --- #
        for line in lines:
            with blame(line):
                task_syn, new_member_field_mapping, list_lookup = line.value

                lst = lists[list_lookup]
                list_syn_to_attr = syn_to_attr.get(lst.list_id, frozendict())

                task = self._task_access_service.get_loaded_by_syn_or_raise(
                    syn_to_task.get(lst.list_id, {}), task_syn
                )

                member_task = _ensure_given(
                    target_user_member, task_id_to_member_task.get(task.task_id)
                )

                current_mfm = (
                    task_id_to_mfm[task.task_id]
                    if task.task_id in task_id_to_mfm
                    else self._field_mapping_build_service.by_attribute(
                        saved_mfm.get(task.task_id, frozendict()), list_syn_to_attr
                    )
                )

                task_id_to_mfm[task.task_id] = (
                    self._field_mapping_build_service.build_edit(
                        edit_mode,
                        current_mfm,
                        new_member_field_mapping,
                        list_syn_to_attr,
                        attr_id_to_collection,
                    )
                )
                edited[task.task_id] = member_task

        return (
            PreparedBulkEditMemberFieldMappings(
                tuple(
                    (member_task, task_id_to_mfm[task_id])
                    for task_id, member_task in edited.items()
                )
            ),
            target_user_member,
        )

    def _get_target_user_member_and_lists_if_permitted(
        self,
        user_lookup: GenericUserLookupT[CtxUserLookupT],
        community_lookup: GenericCommunityLookupT[CtxCommunityLookupT],
        list_names: t.Collection[GenericListLookupT[CtxListLookupT]],
    ) -> tuple[
        ActorMemberEntity,
        SameUserAndMember,
        dict[GenericListLookupT[CtxListLookupT], ListEntity],
        set[ListID],
    ]:
        """Every list named in the files, the member using the command and the member
        the files are for.
        """

        _, community, actor_member = self._ctx.user_community_member(
            CTX_DEFAULT, community_lookup
        )

        target_user = self._ctx.user(user_lookup)

        del user_lookup

        target_member = self._member_access_service.get_target_member_if_actor_member_is_permitted_to_act_for_others(
            target_user, community
        )

        target_user_member = SameUserAndMember(target_user, target_member)

        del target_user, target_member

        lists = self._list_access_service.get_many_strict(
            community, actor_member, list_names
        )

        return (
            actor_member,
            target_user_member,
            lists,
            {lst.list_id for lst in lists.values()},
        )


@dataclass(frozen=True, slots=True, eq=False)
class MemberTaskQueryService[
    CtxUserLookupT,
    CtxCommunityLookupT,
    CtxListLookupT,
]:
    _field_mapping_service: FieldMappingService[
        CtxUserLookupT,
        CtxCommunityLookupT,
        CtxListLookupT,
    ]

    def get_info(
        self,
        user_lookup: GenericUserLookupT[CtxUserLookupT],
        community_lookup: GenericCommunityLookupT[CtxCommunityLookupT],
        list_lookup: GenericListLookupT[CtxListLookupT],
        task_syn: FieldSlotStr,
    ) -> MemberTaskInfo:
        return self._field_mapping_service.get_info(
            task_syn, community_lookup, list_lookup, user_lookup
        )

    def get_summaries(
        self,
        user_lookup: GenericUserLookupT[CtxUserLookupT],
        community_lookup: GenericCommunityLookupT[CtxCommunityLookupT],
        list_lookup: GenericListLookupT[CtxListLookupT],
        filter: FilterT | None,
        sort: t.Sequence[tuple[AttributeSynStr, bool]],
        yield_: t.Sequence[AttributeSynStr],
    ) -> frozendict[
        AttributeEntity[AnyAttributeTypeT],
        tuple[tuple[SlotTypeT, ...], ...],
    ]:
        return self._field_mapping_service.get_summaries(
            filter, sort, yield_, community_lookup, list_lookup, user_lookup, False
        )

    def get_summaries_missing(
        self,
        user_lookup: GenericUserLookupT[CtxUserLookupT],
        community_lookup: GenericCommunityLookupT[CtxCommunityLookupT],
        list_lookup: GenericListLookupT[CtxListLookupT],
        filter: FilterT | None,
        sort: t.Sequence[tuple[AttributeSynStr, bool]],
        yield_: t.Sequence[AttributeSynStr],
    ) -> frozendict[
        AttributeEntity[TaskAttributeTypeT],
        tuple[tuple[SlotTypeT, ...], ...],
    ]:
        return self._field_mapping_service.get_summaries(
            filter, sort, yield_, community_lookup, list_lookup, user_lookup, True
        )


@dataclass(frozen=True, slots=True, eq=False)
class MemberTaskAccessService[
    CtxUserLookupT,
    CtxCommunityLookupT,
    CtxListLookupT,
]:
    _ctx: GenericServiceContextT[
        CtxUserLookupT,
        CtxCommunityLookupT,
        CtxListLookupT,
    ]

    _member_task_repository: MemberTaskRepository

    def get_member_task_or_raise(
        self,
        user: UserEntity,
        community: CommunityEntity,
        task_id: TaskID,
    ) -> tuple[MemberEntity, MemberTaskEntity]:
        member = self._ctx.member(user, community)

        member_task = self._member_task_repository.get_by_member_id_and_task_id(
            member.member_id, task_id
        )

        if member_task is None:
            raise MemberDoesNotHaveTask(SameUserAndMember(user, member))

        return member, member_task


def _ensure_not_given(
    target_member: SameUserAndMember, task: TaskEntity, already_given: bool
) -> None:
    """Ensure a user doesn't have a task, otherwise raise."""

    if already_given:
        raise MemberAlreadyHasTask(target_member, task)


def _ensure_given(
    target_user_member: SameUserAndMember, member_task: MemberTaskEntity | None
) -> MemberTaskEntity:
    """Ensure a user does have a task, otherwise raise."""

    if member_task is None:
        raise MemberDoesNotHaveTask(target_user_member)

    return member_task
