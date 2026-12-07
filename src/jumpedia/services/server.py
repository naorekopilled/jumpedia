from dataclasses import dataclass

from jumpedia.domain.entities.community import CommunityEntity
from jumpedia.domain.enums.rank import ServerRank
from jumpedia.domain.errors.business import ServerAlreadyLinked
from jumpedia.domain.sentinels.default import CTX_DEFAULT
from jumpedia.domain.value_objects.community import CommunityNameStr

lazy from jumpedia.repositories.community import CommunityRepository
lazy from jumpedia.repositories.server import ServerRepository
lazy from jumpedia.services.contexts import DiscordServiceContext
lazy from jumpedia.services.internal.permission import (
    ServerPermissionService,
)


@dataclass(frozen=True, slots=True, eq=False)
class ServerService:
    _ctx: DiscordServiceContext

    _community_repository: CommunityRepository
    _server_repository: ServerRepository

    _server_permission_service: ServerPermissionService

    def link(self, community_name: CommunityNameStr) -> CommunityEntity:
        self._server_permission_service.ensure_server_rank(
            required_server_rank=ServerRank.ADMINISTRATOR
        )

        community = self._community_repository.get_by_server_id(self._ctx._server_id)
        
        if community is not None:
            raise ServerAlreadyLinked(community)

        community = self._ctx.community(community_name)

        self._server_repository.link(community, self._ctx._server_id)

        return community

    def unlink(self) -> CommunityEntity:
        self._server_permission_service.ensure_server_rank(
            required_server_rank=ServerRank.ADMINISTRATOR
        )

        community = self._ctx.community(CTX_DEFAULT)

        self._server_repository.unlink(self._ctx._server_id)

        return community
