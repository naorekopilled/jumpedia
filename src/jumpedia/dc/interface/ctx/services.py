from dataclasses import dataclass

from jumpedia.dc.service.services.api import ApiService
from jumpedia.dc.service.services.attribute import (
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
    UserLookupT,
)
from jumpedia.dc.service.services.list import (
    ListPrepareService,
    ListQueryService,
    ListService,
)
from jumpedia.dc.service.services.member import (
    MemberQueryService,
    MemberService,
)
from jumpedia.dc.service.services.member_task import (
    MemberTaskPrepareService,
    MemberTaskQueryService,
    MemberTaskService,
)
from jumpedia.dc.service.services.server import ServerService
from jumpedia.dc.service.services.task import (
    TaskPrepareService,
    TaskQueryService,
    TaskService,
)
from jumpedia.dc.service.services.user import UserService


@dataclass(frozen=True, slots=True)
class InterfaceServices:
    """All services needed directly by any Discord interface."""

    api: ApiService
    attribute: AttributeService[UserLookupT, CommunityLookupT, ListLookupT]
    attribute_prepare: AttributePrepareService[
        UserLookupT, CommunityLookupT, ListLookupT
    ]
    attribute_query: AttributeQueryService[UserLookupT, CommunityLookupT, ListLookupT]
    community: CommunityService[UserLookupT, CommunityLookupT, ListLookupT]
    community_prepare: CommunityPrepareService[
        UserLookupT, CommunityLookupT, ListLookupT
    ]
    community_query: CommunityQueryService[UserLookupT, CommunityLookupT, ListLookupT]
    list: ListService[UserLookupT, CommunityLookupT, ListLookupT]
    list_prepare: ListPrepareService[UserLookupT, CommunityLookupT, ListLookupT]
    list_query: ListQueryService[UserLookupT, CommunityLookupT, ListLookupT]
    member: MemberService[UserLookupT, CommunityLookupT, ListLookupT]
    member_query: MemberQueryService[UserLookupT, CommunityLookupT, ListLookupT]
    member_task: MemberTaskService[UserLookupT, CommunityLookupT, ListLookupT]
    member_task_prepare: MemberTaskPrepareService[
        UserLookupT, CommunityLookupT, ListLookupT
    ]
    member_task_query: MemberTaskQueryService[
        UserLookupT, CommunityLookupT, ListLookupT
    ]
    server: ServerService[UserLookupT, CommunityLookupT, ListLookupT]
    task: TaskService[UserLookupT, CommunityLookupT, ListLookupT]
    task_prepare: TaskPrepareService[UserLookupT, CommunityLookupT, ListLookupT]
    task_query: TaskQueryService[UserLookupT, CommunityLookupT, ListLookupT]
    user: UserService
