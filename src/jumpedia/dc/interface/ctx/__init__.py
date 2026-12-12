import functools
import types as ts
import typing as t
from dataclasses import dataclass

import discord
from sqlalchemy.orm import Session

import jumpedia.shared.infrastructure.repository.db.session
from jumpedia.dc.interface.ctx import domain_error_handling
from jumpedia.shared.domain.enums.rank import ServerRank
from jumpedia.shared.domain.errors.business import (
    AnyBusinessErrorT,
    FileLineError,
    NotInServer,
)
from jumpedia.shared.domain.errors.internal import InternalError
from jumpedia.shared.domain.typing.common import ID
from jumpedia.shared.domain.typing.server import ServerID
from jumpedia.shared.domain.typing.user import UserID
from jumpedia.shared.domain.value_objects.file_line import FileLine
from jumpedia.shared.domain.value_objects.user import UserNameStr
from jumpedia.dc.interface.interfaces.base import BaseInterface
from jumpedia.dc.interface.ctx import (
    dsl_error_handling,
)
from jumpedia.dc.interface.ctx.services import InterfaceServices
from jumpedia.dc.interface.msg import messages
from jumpedia.dc.service.services.api import ApiService
from jumpedia.dc.service.services.attribute import (
    AttributeAccessService,
    AttributePrepareService,
    AttributeQueryService,
    AttributeService,
)
from jumpedia.dc.service.services.community import (
    CommunityPrepareService,
    CommunityQueryService,
    CommunityService,
)
from jumpedia.dc.service.ctx import (
    CommunityLookupT,
    ListLookupT,
    ServiceContext,
    UserLookupT,
)
from jumpedia.dc.service.dtos.user import UserData
from jumpedia.dc.service.services.internal.collection import (
    CollectionBuildService,
)
from jumpedia.dc.service.services.internal.edit_mode import EditModeService
from jumpedia.dc.service.services.internal.field_mapping import (
    FieldMappingBuildService,
    FieldMappingExtractionService,
    FieldMappingService,
    FieldMappingTransformationService,
)
from jumpedia.dc.service.services.internal.permission import (
    PermissionService,
    ServerPermissionService,
)
from jumpedia.dc.service.services.internal.slot_type import SlotTypeService
from jumpedia.dc.service.services.internal.strs import StrsService
from jumpedia.dc.service.services.list import (
    ListAccessService,
    ListPrepareService,
    ListQueryService,
    ListService,
)
from jumpedia.dc.service.services.member import (
    MemberAccessService,
    MemberExistenceService,
    MemberQueryService,
    MemberService,
)
from jumpedia.dc.service.services.member_task import (
    MemberTaskAccessService,
    MemberTaskPrepareService,
    MemberTaskQueryService,
    MemberTaskService,
)
from jumpedia.dc.service.services.server import ServerService
from jumpedia.dc.service.services.task import (
    TaskAccessService,
    TaskPrepareService,
    TaskQueryService,
    TaskService,
)
from jumpedia.dc.service.services.user import UserExistenceService, UserService
from jumpedia.shared.interface.dsls.core.errors.base import DslError
from jumpedia.shared.interface.dsls.core.errors.eval import AnyEvalErrorT
from jumpedia.shared.interface.dsls.core.errors.lex import AnyLexErrorT
from jumpedia.shared.interface.dsls.core.errors.parse import AnyParseErrorT
from jumpedia.shared.infrastructure.repository.repositories.api_key import ApiKeyRepository
from jumpedia.shared.infrastructure.repository.repositories.attribute import AttributeRepository
from jumpedia.shared.infrastructure.repository.repositories.collection_entry import CollectionEntryRepository
from jumpedia.shared.infrastructure.repository.repositories.community import CommunityRepository
from jumpedia.shared.infrastructure.repository.repositories.field_slot import FieldSlotRepository
from jumpedia.shared.infrastructure.repository.repositories.list import ListRepository
from jumpedia.shared.infrastructure.repository.repositories.member import MemberRepository
from jumpedia.shared.infrastructure.repository.repositories.member_field_slot import MemberFieldSlotRepository
from jumpedia.shared.infrastructure.repository.repositories.member_task import MemberTaskRepository
from jumpedia.shared.infrastructure.repository.repositories.server import ServerRepository
from jumpedia.shared.infrastructure.repository.repositories.task import TaskRepository
from jumpedia.shared.infrastructure.repository.repositories.user import UserRepository


@dataclass(frozen=True, slots=True)
class InterfaceContext:
    services: InterfaceServices
    interaction: discord.Interaction
    session: Session


def _get_server_rank(member: discord.Member) -> ServerRank:
    owner = member.guild.owner

    if owner is not None and member.id == owner.id:
        return ServerRank.OWNER

    if member.guild_permissions.administrator:
        return ServerRank.ADMINISTRATOR

    return ServerRank.USER


def _create_discord_interfaces_services_object(
    session: Session, server_member: discord.Member
) -> InterfaceServices:
    api_key_repository = ApiKeyRepository(session)
    attribute_repository = AttributeRepository(session)
    collection_entry_repository = CollectionEntryRepository(session)
    community_repository = CommunityRepository(session)
    field_slot_repository = FieldSlotRepository(session)
    list_repository = ListRepository(session)
    member_repository = MemberRepository(session)
    member_field_slot_repository = MemberFieldSlotRepository(session)
    member_task_repository = MemberTaskRepository(session)
    task_repository = TaskRepository(session)
    user_repository = UserRepository(session)
    server_repository = ServerRepository(session)

    user_existence_service = UserExistenceService(user_repository)

    ctx = ServiceContext(
        user_existence_service.get_or_create(
            UserData(UserID(ID(server_member.id)), UserNameStr(server_member.name))
        ),
        ServerID(ID(server_member.guild.id)),
        _get_server_rank(server_member),
        user_repository,
        community_repository,
        member_repository,
        list_repository,
    )

    member_existence_service = MemberExistenceService(member_repository)
    permission_service = PermissionService()
    server_permission_service = ServerPermissionService()

    member_access_service = MemberAccessService(
        ctx,
        permission_service,
    )
    list_access_service: ListAccessService[
        UserLookupT, CommunityLookupT, ListLookupT
    ] = ListAccessService(ctx, list_repository)
    attribute_access_service: AttributeAccessService = AttributeAccessService(
        attribute_repository
    )
    slot_type_service = SlotTypeService()
    strs_service = StrsService()
    collection_build_service = CollectionBuildService(slot_type_service, strs_service)
    edit_mode_service = EditModeService(strs_service)
    field_mapping_extraction_service = FieldMappingExtractionService()
    field_mapping_transformation_service = FieldMappingTransformationService(
        slot_type_service
    )
    task_access_service: TaskAccessService[
        UserLookupT, CommunityLookupT, ListLookupT
    ] = TaskAccessService(task_repository, edit_mode_service, strs_service)
    member_task_access_service: MemberTaskAccessService[
        UserLookupT, CommunityLookupT, ListLookupT
    ] = MemberTaskAccessService(ctx, member_task_repository)
    field_mapping_service: FieldMappingService[
        UserLookupT, CommunityLookupT, ListLookupT
    ] = FieldMappingService(
        ctx,
        attribute_repository,
        collection_entry_repository,
        field_slot_repository,
        member_field_slot_repository,
        member_repository,
        member_task_repository,
        task_repository,
        user_repository,
        field_mapping_extraction_service,
        field_mapping_transformation_service,
        member_task_access_service,
        slot_type_service,
        task_access_service,
    )
    field_mapping_build_service = FieldMappingBuildService(
        edit_mode_service, slot_type_service
    )

    api_service = ApiService(
        ctx,
        api_key_repository,
        permission_service,
    )
    attribute_prepare_service = AttributePrepareService(
        ctx, attribute_access_service, permission_service
    )
    attribute_service: AttributeService[UserLookupT, CommunityLookupT, ListLookupT] = (
        AttributeService(
            ctx,
            attribute_repository,
            collection_entry_repository,
            field_slot_repository,
            task_repository,
            attribute_access_service,
            collection_build_service,
            edit_mode_service,
            permission_service,
            strs_service,
        )
    )
    attribute_query_service: AttributeQueryService[
        UserLookupT, CommunityLookupT, ListLookupT
    ] = AttributeQueryService(
        ctx,
        attribute_repository,
        collection_entry_repository,
        attribute_access_service,
    )
    list_service: ListService[UserLookupT, CommunityLookupT, ListLookupT] = ListService(
        ctx, attribute_repository, list_repository, permission_service
    )
    community_prepare_service: CommunityPrepareService[
        UserLookupT, CommunityLookupT, ListLookupT
    ] = CommunityPrepareService(ctx, permission_service)
    community_service: CommunityService[UserLookupT, CommunityLookupT, ListLookupT] = (
        CommunityService(
            ctx,
            community_repository,
            server_repository,
            list_service,
            member_existence_service,
            permission_service,
        )
    )
    community_query_service: CommunityQueryService[
        UserLookupT, CommunityLookupT, ListLookupT
    ] = CommunityQueryService(
        ctx, community_repository, list_repository, member_repository, task_repository
    )
    list_prepare_service: ListPrepareService[
        UserLookupT, CommunityLookupT, ListLookupT
    ] = ListPrepareService(ctx, permission_service)
    list_query_service: ListQueryService[UserLookupT, CommunityLookupT, ListLookupT] = (
        ListQueryService(
            ctx,
            attribute_repository,
            list_repository,
            task_repository,
        )
    )
    member_service: MemberService[UserLookupT, CommunityLookupT, ListLookupT] = (
        MemberService(
            ctx,
            member_repository,
            member_access_service,
            permission_service,
        )
    )
    member_query_service: MemberQueryService[
        UserLookupT, CommunityLookupT, ListLookupT
    ] = MemberQueryService(
        ctx,
        list_repository,
    )
    member_task_service: MemberTaskService[
        UserLookupT, CommunityLookupT, ListLookupT
    ] = MemberTaskService(
        ctx,
        attribute_repository,
        collection_entry_repository,
        member_field_slot_repository,
        member_task_repository,
        field_mapping_build_service,
        member_access_service,
        task_access_service,
    )
    member_task_prepare_service: MemberTaskPrepareService[
        UserLookupT, CommunityLookupT, ListLookupT
    ] = MemberTaskPrepareService(
        ctx,
        attribute_repository,
        collection_entry_repository,
        member_field_slot_repository,
        member_task_repository,
        task_repository,
        field_mapping_build_service,
        list_access_service,
        member_access_service,
        task_access_service,
    )
    member_task_query_service: MemberTaskQueryService[
        UserLookupT, CommunityLookupT, ListLookupT
    ] = MemberTaskQueryService(field_mapping_service)
    server_service: ServerService[UserLookupT, CommunityLookupT, ListLookupT] = (
        ServerService(
            ctx,
            server_repository,
            server_permission_service,
        )
    )
    task_prepare_service: TaskPrepareService[
        UserLookupT, CommunityLookupT, ListLookupT
    ] = TaskPrepareService(
        ctx,
        attribute_repository,
        collection_entry_repository,
        field_slot_repository,
        task_repository,
        field_mapping_build_service,
        list_access_service,
        permission_service,
        task_access_service,
    )
    task_service: TaskService[UserLookupT, CommunityLookupT, ListLookupT] = TaskService(
        ctx,
        attribute_repository,
        collection_entry_repository,
        field_slot_repository,
        task_repository,
        field_mapping_build_service,
        permission_service,
        task_access_service,
    )
    task_query_service: TaskQueryService[UserLookupT, CommunityLookupT, ListLookupT] = (
        TaskQueryService(field_mapping_service)
    )
    user_service: UserService = UserService(
        ctx, user_repository, permission_service, user_existence_service
    )

    return InterfaceServices(
        api=api_service,
        attribute=attribute_service,
        attribute_prepare=attribute_prepare_service,
        attribute_query=attribute_query_service,
        community=community_service,
        community_prepare=community_prepare_service,
        community_query=community_query_service,
        list=list_service,
        list_prepare=list_prepare_service,
        list_query=list_query_service,
        member=member_service,
        member_query=member_query_service,
        member_task=member_task_service,
        member_task_prepare=member_task_prepare_service,
        member_task_query=member_task_query_service,
        server=server_service,
        task=task_service,
        task_prepare=task_prepare_service,
        task_query=task_query_service,
        user=user_service,
    )


async def _handle_error(
    interaction: discord.Interaction,
    e: Exception,
    file_line: FileLine | None = None,
) -> None:
    if isinstance(e, t.get_args(AnyBusinessErrorT.__value__)):
        e = t.cast(AnyBusinessErrorT, e)
        await domain_error_handling.handle_domain_error(interaction, e, file_line)

    elif isinstance(e, t.get_args(AnyLexErrorT.__value__)):
        e = t.cast(AnyLexErrorT, e)
        await dsl_error_handling.handle_lex_error(interaction, e, file_line)

    elif isinstance(e, t.get_args(AnyParseErrorT.__value__)):
        e = t.cast(AnyParseErrorT, e)
        await dsl_error_handling.handle_parse_error(interaction, e, file_line)

    elif isinstance(e, t.get_args(AnyEvalErrorT.__value__)):
        e = t.cast(AnyEvalErrorT, e)
        await dsl_error_handling.handle_eval_error(interaction, e, file_line)

    else:
        raise TypeError(f"'{e=}' is not any business or DSL error type")


type FuncIn[T, **P] = t.Callable[
    t.Concatenate[T, InterfaceContext, P],
    ts.CoroutineType[None, None, None],
]

type FuncOut[T, **P] = t.Callable[
    t.Concatenate[T, discord.Interaction, P], ts.CoroutineType[None, None, None]
]


def with_context[T: BaseInterface, **P](
    *, ephemeral: bool = False
) -> t.Callable[
    [FuncIn[T, P]],
    FuncOut[T, P],
]:
    """Adapt the discord.py command callback to fit our API.

    With `ephemeral`, every answer of the command is only visible to its user.
    """

    def decorator(
        func: FuncIn[T, P],
    ) -> FuncOut[T, P]:
        @functools.wraps(func)
        async def wrapper(
            self: T,
            interaction: discord.Interaction,
            *args: P.args,
            **kwargs: P.kwargs,
        ) -> None:
            try:
                await interaction.response.defer(ephemeral=ephemeral)
            except discord.NotFound:
                # Sometimes happens when there is some kind of big lag.
                # Ignore this request and just let the user redo it as we are too late
                # to save anything either way.
                return

            with jumpedia.shared.infrastructure.repository.db.session.get_session() as session:
                try:
                    member = interaction.user

                    if not isinstance(member, discord.Member):
                        raise NotInServer()

                    services = _create_discord_interfaces_services_object(
                        session, member
                    )

                    await func(
                        self,
                        InterfaceContext(
                            services,
                            interaction,
                            session,
                        ),
                        *args,
                        **kwargs,
                    )
                except FileLineError as e:
                    # Shown like the original error, with the line added below it.
                    await _handle_error(
                        interaction,
                        e.original,
                        FileLine(e.line_index, e.line_text.raw, e.option_name),
                    )

                except (*t.get_args(AnyBusinessErrorT.__value__), DslError) as e:
                    await _handle_error(interaction, e)

                except InternalError, Exception:
                    await messages.error(
                        interaction,
                        t"Unhandled",
                        t"An unhandled exception (unexpected error) occurred!\n"
                        + t"Please try again later...",
                    )
                    raise

        return wrapper

    return decorator
