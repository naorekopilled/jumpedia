from dataclasses import dataclass

from jumpedia.domain.sentinels.default import CTX_DEFAULT
from jumpedia.services.api import ApiService
from jumpedia.services.attribute import (
    AttributePrepareService,
    AttributeQueryService,
    AttributeService,
)
from jumpedia.services.community import (
    CommunityPrepareService,
    CommunityQueryService,
    CommunityService,
)
from jumpedia.services.list import ListPrepareService, ListQueryService, ListService
from jumpedia.services.member import MemberQueryService, MemberService
from jumpedia.services.member_task import (
    MemberTaskPrepareService,
    MemberTaskQueryService,
    MemberTaskService,
)
from jumpedia.services.server import ServerService
from jumpedia.services.task import TaskPrepareService, TaskQueryService, TaskService
from jumpedia.services.user import UserService


@dataclass(frozen=True, slots=True)
class DiscordInterfaceServices:
    """All services needed directly by any Discord interface."""

    api: ApiService
    attribute: AttributeService[CTX_DEFAULT]
    attribute_prepare: AttributePrepareService
    attribute_query: AttributeQueryService[CTX_DEFAULT]
    community: CommunityService
    community_prepare: CommunityPrepareService
    community_query: CommunityQueryService
    list: ListService
    list_prepare: ListPrepareService
    list_query: ListQueryService
    member: MemberService
    member_query: MemberQueryService
    member_task: MemberTaskService[CTX_DEFAULT, CTX_DEFAULT]
    member_task_prepare: MemberTaskPrepareService[CTX_DEFAULT]
    member_task_query: MemberTaskQueryService[CTX_DEFAULT]
    server: ServerService
    task: TaskService[CTX_DEFAULT]
    task_prepare: TaskPrepareService[CTX_DEFAULT]
    task_query: TaskQueryService[CTX_DEFAULT]
    user: UserService
