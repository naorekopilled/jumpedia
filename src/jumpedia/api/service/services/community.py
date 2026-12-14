from jumpedia.api.service.ctx import ServiceContext
from dataclasses import dataclass

from jumpedia.shared.domain.entities.community import CommunityEntity
from jumpedia.shared.service.ctx.protocols import (
    GenericCommunityLookupT,
    GenericServiceContextT,
)
from jumpedia.shared.infrastructure.repository.repositories.community import CommunityRepository

@dataclass(frozen=True, slots=True, eq=False)
class CommunityService:
    _ctx: ServiceContext

    _community_repository: CommunityRepository

    def create(self, )

@dataclass(frozen=True, slots=True, eq=False)
class CommunityQueryService[
    CtxUserLookupT,
    CtxCommunityLookupT,
    CtxListLookupT,
]:
    _ctx: GenericServiceContextT[
        CtxUserLookupT,
        CtxCommunityLookupT,
        CtxListLookupT,
    ]

    _community_repository: CommunityRepository

    def get_info(
        self, community_lookup: GenericCommunityLookupT[CtxCommunityLookupT]
    ) -> CommunityEntity:
        return self._ctx.community(community_lookup)

    def get_summaries(self) -> tuple[CommunityEntity, ...]:
        return self._community_repository.get_all()
