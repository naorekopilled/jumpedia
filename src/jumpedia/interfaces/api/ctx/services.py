from dataclasses import dataclass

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
from jumpedia.services.contexts.api import (
    ApiCommunityLookupT,
    ApiListLookupT,
    ApiUserLookupT,
)
from jumpedia.services.list import ListPrepareService, ListQueryService, ListService
from jumpedia.services.member import MemberQueryService, MemberService
from jumpedia.services.member_task import (
    MemberTaskPrepareService,
    MemberTaskQueryService,
    MemberTaskService,
)
from jumpedia.services.task import TaskPrepareService, TaskQueryService, TaskService
from jumpedia.services.user import UserService


@dataclass(frozen=True, slots=True)
class ApiInterfaceServices:
    """All services needed directly by any API interface."""

    attribute: AttributeService[ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT]
    attribute_prepare: AttributePrepareService[
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
    ]
    attribute_query: AttributeQueryService[
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
    ]
    community: CommunityService[ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT]
    community_prepare: CommunityPrepareService[
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
    ]
    community_query: CommunityQueryService[
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
    ]
    list: ListService[ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT]
    list_prepare: ListPrepareService[
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
    ]
    list_query: ListQueryService[ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT]
    member: MemberService[ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT]
    member_query: MemberQueryService[
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
    ]
    member_task: MemberTaskService[ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT]
    member_task_prepare: MemberTaskPrepareService[
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
    ]
    member_task_query: MemberTaskQueryService[
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
    ]
    task: TaskService[ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT]
    task_prepare: TaskPrepareService[
        ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT
    ]
    task_query: TaskQueryService[ApiUserLookupT, ApiCommunityLookupT, ApiListLookupT]
    user: UserService
