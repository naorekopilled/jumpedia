from dataclasses import dataclass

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
from jumpedia.services.contexts.discord import (
    DiscordCommunityLookupT,
    DiscordListLookupT,
    DiscordUserLookupT,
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
    attribute: AttributeService[
        DiscordUserLookupT, DiscordCommunityLookupT, DiscordListLookupT
    ]
    attribute_prepare: AttributePrepareService[
        DiscordUserLookupT, DiscordCommunityLookupT, DiscordListLookupT
    ]
    attribute_query: AttributeQueryService[
        DiscordUserLookupT, DiscordCommunityLookupT, DiscordListLookupT
    ]
    community: CommunityService[
        DiscordUserLookupT, DiscordCommunityLookupT, DiscordListLookupT
    ]
    community_prepare: CommunityPrepareService[
        DiscordUserLookupT, DiscordCommunityLookupT, DiscordListLookupT
    ]
    community_query: CommunityQueryService[
        DiscordUserLookupT, DiscordCommunityLookupT, DiscordListLookupT
    ]
    list: ListService[DiscordUserLookupT, DiscordCommunityLookupT, DiscordListLookupT]
    list_prepare: ListPrepareService[
        DiscordUserLookupT, DiscordCommunityLookupT, DiscordListLookupT
    ]
    list_query: ListQueryService[
        DiscordUserLookupT, DiscordCommunityLookupT, DiscordListLookupT
    ]
    member: MemberService[
        DiscordUserLookupT, DiscordCommunityLookupT, DiscordListLookupT
    ]
    member_query: MemberQueryService[
        DiscordUserLookupT, DiscordCommunityLookupT, DiscordListLookupT
    ]
    member_task: MemberTaskService[
        DiscordUserLookupT, DiscordCommunityLookupT, DiscordListLookupT
    ]
    member_task_prepare: MemberTaskPrepareService[
        DiscordUserLookupT, DiscordCommunityLookupT, DiscordListLookupT
    ]
    member_task_query: MemberTaskQueryService[
        DiscordUserLookupT, DiscordCommunityLookupT, DiscordListLookupT
    ]
    server: ServerService[
        DiscordUserLookupT, DiscordCommunityLookupT, DiscordListLookupT
    ]
    task: TaskService[DiscordUserLookupT, DiscordCommunityLookupT, DiscordListLookupT]
    task_prepare: TaskPrepareService[
        DiscordUserLookupT, DiscordCommunityLookupT, DiscordListLookupT
    ]
    task_query: TaskQueryService[
        DiscordUserLookupT, DiscordCommunityLookupT, DiscordListLookupT
    ]
    user: UserService
