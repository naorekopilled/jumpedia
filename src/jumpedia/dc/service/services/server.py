from dataclasses import dataclass

from jumpedia.shared.domain.entities.community import CommunityEntity
from jumpedia.shared.domain.enums.rank import ServerRank
from jumpedia.shared.domain.errors.business import ServerAlreadyLinked
from jumpedia.shared.domain.sentinels.default import CTX_DEFAULT
from jumpedia.shared.service.ctx.protocols import GenericServerServiceContextT
lazy from jumpedia.shared.service.ctx.types import (
    NoDefaultGenericCommunityLookupT,
)
lazy from jumpedia.dc.service.services.internal.permission import (
    ServerPermissionService,
)
lazy from jumpedia.shared.infrastructure.repository.repositories.server import ServerRepository


@dataclass(frozen=True, slots=True, eq=False)
class ServerService[
    CtxUserLookupT,
    CtxCommunityLookupT,
    CtxListLookupT,
]:
    _ctx: GenericServerServiceContextT[
        CtxUserLookupT,
        CtxCommunityLookupT | CTX_DEFAULT,
        CtxListLookupT,
    ]

    _server_repository: ServerRepository

    _server_permission_service: ServerPermissionService

    def link(
        self, community_lookup: NoDefaultGenericCommunityLookupT[CtxCommunityLookupT]
    ) -> CommunityEntity:
        self._server_permission_service.ensure_server_rank(
            self._ctx.user(CTX_DEFAULT),
            self._ctx.server_rank(),
            ServerRank.ADMINISTRATOR,
        )

        community = self._ctx.community(CTX_DEFAULT, optional=True)

        if community is not None:
            raise ServerAlreadyLinked(community)

        community = self._ctx.community(community_lookup)

        self._server_repository.link(community, self._ctx.server_id())

        return community

    def unlink(self) -> CommunityEntity:
        self._server_permission_service.ensure_server_rank(
            self._ctx.user(CTX_DEFAULT),
            self._ctx.server_rank(),
            ServerRank.ADMINISTRATOR,
        )

        community = self._ctx.community(CTX_DEFAULT)  # Throws if not linked

        self._server_repository.unlink(self._ctx.server_id())

        return community
