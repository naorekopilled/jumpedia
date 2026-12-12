from dataclasses import dataclass

from jumpedia.domain.entities.community import CommunityEntity
from jumpedia.services.contexts.typing import (
    GenericCommunityLookupT,
    GenericServiceContextT,
)


@dataclass(frozen=True, slots=True, eq=False)
class ApiCommunityQueryService[
    CtxUserLookupT,
    CtxCommunityLookupT,
    CtxListLookupT,
]:
    _ctx: GenericServiceContextT[
        CtxUserLookupT,
        CtxCommunityLookupT,
        CtxListLookupT,
    ]

    def get_info(
        self, community_lookup: GenericCommunityLookupT[CtxCommunityLookupT]
    ) -> CommunityEntity:
        return self._ctx.community(community_lookup)
