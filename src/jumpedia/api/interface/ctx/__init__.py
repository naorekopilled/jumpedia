import functools
import typing as t
from dataclasses import dataclass

from fastapi import Depends
from fastapi.requests import Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

import jumpedia.shared.infrastructure.repository.db.session
from jumpedia.shared.domain.errors.business import (
    InvalidApiKey,
)
from jumpedia.shared.domain.typing.api_key import ApiKeyString
from jumpedia.shared.domain.value_objects.api_key import NakedApiKey
from jumpedia.api.interface.interfaces.base import BaseInterface
from jumpedia.api.interface.ctx.http_method import HttpMethod
from jumpedia.api.interface.ctx.services import InterfaceServices
from jumpedia.api.service.services.community import CommunityQueryService
from jumpedia.api.service.ctx import (
    CommunityLookupT,
    ListLookupT,
    ServiceContext,
    UserLookupT,
)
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
    session: Session


def _create_interface_services_object(
    session: Session, naked_api_key: NakedApiKey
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

    api_key = api_key_repository.get_by_hash(naked_api_key.hash)

    if api_key is None:
        raise InvalidApiKey()

    user = user_repository.get_by_user_id_or_raise(api_key.user_id)

    ctx = ServiceContext(
        user,
        user_repository,
        community_repository,
        member_repository,
        list_repository,
    )

    community_query_service: CommunityQueryService[
        UserLookupT, CommunityLookupT, ListLookupT
    ] = CommunityQueryService(ctx, community_repository)

    return InterfaceServices(community_query_service)


type FuncIn[T, **P] = t.Callable[
    t.Concatenate[T, InterfaceContext, P],
    t.Coroutine[t.Any, t.Any, t.Any],
]

type FuncOut[T, **P] = t.Callable[
    t.Concatenate[T, Request, HTTPAuthorizationCredentials, P],
    t.Coroutine[t.Any, t.Any, t.Any],
]


security = HTTPBearer()

FROM_MEHOD_NAME = sentinel("FROM_MEHOD_NAME")

def with_route_and_context[T: BaseInterface, **P](
    path: str | FROM_MEHOD_NAME = FROM_MEHOD_NAME,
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
            with jumpedia.shared.infrastructure.repository.db.session.get_session() as session:
                try:
                    ctx = InterfaceContext(
                        _create_interface_services_object(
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
