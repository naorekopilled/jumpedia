from dataclasses import dataclass

from jumpedia.api.service.services.community import (
    CommunityQueryService, CommunityService,
)
from jumpedia.api.service.ctx import (
    CommunityLookupT,
    ListLookupT,
    UserLookupT,
)


@dataclass(frozen=True, slots=True)
class InterfaceServices:
    """All services needed directly by any API interface."""

    community: CommunityService
    community_query: CommunityQueryService[UserLookupT, CommunityLookupT, ListLookupT]
