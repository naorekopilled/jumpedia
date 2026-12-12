import enum
import functools
import typing as t
from dataclasses import dataclass

from fastapi import Depends
from fastapi.requests import Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

import jumpedia.db.session
from jumpedia.domain.errors.business import (
    InvalidApiKey,
)
from jumpedia.domain.typing.api_key import ApiKeyString
from jumpedia.domain.value_objects.api_key import NakedApiKey
from jumpedia.interfaces.api.base import BaseApiInterface
from jumpedia.interfaces.api.ctx.http_method import HttpMethod
from jumpedia.interfaces.api.ctx.services import ApiInterfaceServices
from jumpedia.repositories.api_key import ApiKeyRepository
from jumpedia.repositories.attribute import AttributeRepository
from jumpedia.repositories.collection_entry import CollectionEntryRepository
from jumpedia.repositories.community import CommunityRepository
from jumpedia.repositories.field_slot import FieldSlotRepository
from jumpedia.repositories.list import ListRepository
from jumpedia.repositories.member import MemberRepository
from jumpedia.repositories.member_field_slot import MemberFieldSlotRepository
from jumpedia.repositories.member_task import MemberTaskRepository
from jumpedia.repositories.server import ServerRepository
from jumpedia.repositories.task import TaskRepository
from jumpedia.repositories.user import UserRepository
from jumpedia.services.attribute import (
    AttributeAccessService,
    AttributePrepareService,
    AttributeQueryService,
    AttributeService,
)
from jumpedia.services.community import (
    CommunityPrepareService,
    CommunityQueryService,
    CommunityService,
)
from jumpedia.services.contexts.api import (
    ApiCommunityLookupT,
    ApiListLookupT,
    ApiServiceContext,
    ApiUserLookupT,
)
from jumpedia.services.internal.collection import CollectionBuildService
from jumpedia.services.internal.edit_mode import EditModeService
from jumpedia.services.internal.field_mapping import (
    FieldMappingBuildService,
    FieldMappingExtractionService,
    FieldMappingService,
    FieldMappingTransformationService,
)
from jumpedia.services.internal.permission import (
    PermissionService,
)
from jumpedia.services.internal.slot_type import SlotTypeService
from jumpedia.services.internal.strs import StrsService
from jumpedia.services.list import (
    ListAccessService,
    ListPrepareService,
    ListQueryService,
    ListService,
)
from jumpedia.services.member import (
    MemberAccessService,
    MemberExistenceService,
    MemberQueryService,
    MemberService,
)
from jumpedia.services.member_task import (
    MemberTaskAccessService,
    MemberTaskPrepareService,
    MemberTaskQueryService,
    MemberTaskService,
)
from jumpedia.services.task import (
    TaskAccessService,
    TaskPrepareService,
    TaskQueryService,
    TaskService,
)
from jumpedia.services.user import UserExistenceService, UserService


@dataclass(frozen=True, slots=True)
class ApiInterfaceContext:
    services: ApiInterfaceServices
    session: Session


def _create_api_interfaces_services_object(
    session: Session, naked_api_key: NakedApiKey
) -> ApiInterfaceServices:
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

    api_key = api_key_repository.get_by_hash(naked_api_key.hash)

    if api_key is None:
        raise InvalidApiKey()

    user = user_repository.get_by_user_id_or_raise(api_key.user_id)

    ctx = ApiServiceContext(
        user,
        user_repository,
        community_repository,
        member_repository,
        list_repository,
    )

    member_existence_service = MemberExistenceService(member_repository)
    permission_service = PermissionService()

    member_access_service = MemberAccessService(
        ctx,
        permission_service,
    )
    list_access_service: ListAccessService[
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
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
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
    ] = TaskAccessService(task_repository, edit_mode_service, strs_service)
    member_task_access_service: MemberTaskAccessService[
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
    ] = MemberTaskAccessService(ctx, member_task_repository)
    field_mapping_service: FieldMappingService[
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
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

    attribute_prepare_service = AttributePrepareService(
        ctx, attribute_access_service, permission_service
    )
    attribute_service: AttributeService[
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
    ] = AttributeService(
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
    attribute_query_service: AttributeQueryService[
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
    ] = AttributeQueryService(
        ctx,
        attribute_repository,
        collection_entry_repository,
        attribute_access_service,
    )
    list_service: ListService[ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT] = (
        ListService(ctx, attribute_repository, list_repository, permission_service)
    )
    community_prepare_service: CommunityPrepareService[
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
    ] = CommunityPrepareService(ctx, permission_service)
    community_service: CommunityService[
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
    ] = CommunityService(
        ctx,
        community_repository,
        server_repository,
        list_service,
        member_existence_service,
        permission_service,
    )
    community_query_service: CommunityQueryService[
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
    ] = CommunityQueryService(
        ctx, community_repository, list_repository, member_repository, task_repository
    )
    list_prepare_service: ListPrepareService[
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
    ] = ListPrepareService(ctx, permission_service)
    list_query_service: ListQueryService[
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
    ] = ListQueryService(
        ctx,
        attribute_repository,
        list_repository,
        task_repository,
    )
    member_service: MemberService[
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
    ] = MemberService(
        ctx,
        member_repository,
        member_access_service,
        permission_service,
    )
    member_query_service: MemberQueryService[
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
    ] = MemberQueryService(
        ctx,
        list_repository,
    )
    member_task_service: MemberTaskService[
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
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
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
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
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
    ] = MemberTaskQueryService(field_mapping_service)
    task_prepare_service: TaskPrepareService[
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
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
    task_service: TaskService[ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT] = (
        TaskService(
            ctx,
            attribute_repository,
            collection_entry_repository,
            field_slot_repository,
            task_repository,
            field_mapping_build_service,
            permission_service,
            task_access_service,
        )
    )
    task_query_service: TaskQueryService[
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
    ] = TaskQueryService(field_mapping_service)
    user_service: UserService = UserService(
        ctx, user_repository, permission_service, user_existence_service
    )

    return ApiInterfaceServices(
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
        task=task_service,
        task_prepare=task_prepare_service,
        task_query=task_query_service,
        user=user_service,
    )


type FuncIn[T, **P] = t.Callable[
    t.Concatenate[T, ApiInterfaceContext, P],
    t.Coroutine[t.Any, t.Any, t.Any],
]

type FuncOut[T, **P] = t.Callable[
    t.Concatenate[T, Request, HTTPAuthorizationCredentials, P],
    t.Coroutine[t.Any, t.Any, t.Any],
]


security = HTTPBearer()


def with_route_and_context[T: BaseApiInterface, **P](
    path: str,
    *,
    method: HttpMethod,
    **route_kwargs: t.Any,
) -> t.Callable[
    [FuncIn[T, P]],
    FuncOut[T, P],
]:
    def decorator(
        func: FuncIn[T, P],
    ) -> FuncOut[T, P]:
        @functools.wraps(func)
        async def wrapper(
            self: T,
            request: Request,
            credentials: t.Annotated[
                HTTPAuthorizationCredentials,
                Depends(security),
            ],
            *args: P.args,
            **kwargs: P.kwargs,
        ) -> t.Any:
            with jumpedia.db.session.get_session() as session:
                try:
                    ctx = ApiInterfaceContext(
                        _create_api_interfaces_services_object(
                            session,
                            NakedApiKey(ApiKeyString(credentials.credentials)),
                        ),
                        session,
                    )

                    return await func(self, ctx, *args, **kwargs)
                except ...:
                    raise ...

        wrapper.__api_route__ = (path, method, route_kwargs)  # ty: ignore[missing-attribute]

        return wrapper

    return decorator
