from jumpedia.api.interface.schemas.requests.community import CommunityCreateRequestT
import typing as t

from fastapi import Query, Body

from jumpedia.api.interface import ctx
from jumpedia.api.interface.ctx.http_method import HttpMethod
from jumpedia.api.interface.interfaces.base import BaseInterface
from jumpedia.api.interface.serialize.community import community_entity_to_dict
from jumpedia.api.interface.schemas.responses.community import CommunityEntityDictT
from jumpedia.shared.domain.typing.community import CommunityID


class CommunityInterface(BaseInterface, prefix="/community", tags=["Community"]):
    @ctx.with_route_and_context(method=HttpMethod.GET)
    async def info(
        self,
        ctx: ctx.InterfaceContext,
        community_id: t.Annotated[CommunityID, Query()],
    ) -> CommunityEntityDictT:
        return community_entity_to_dict(
            ctx.services.community_query.get_info(community_id)
        )

    @ctx.with_route_and_context(method=HttpMethod.PUT)
    async def create(
        self,
        ctx: ctx.InterfaceContext,
        data: t.Annotated[CommunityCreateRequestT, Body()],
    ) -> CommunityEntityDictT:
        ctx.services.community
