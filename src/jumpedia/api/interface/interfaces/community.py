import typing as t

from fastapi import Query

from jumpedia.shared.domain.typing.community import CommunityID
from jumpedia.api.interface import ctx
from jumpedia.api.interface.interfaces.base import BaseInterface
from jumpedia.api.interface.ctx.http_method import HttpMethod
from jumpedia.api.interface.serialize.typing.community import CommunityDictT


class CommunityInterface(BaseInterface, prefix="/community", tags=["Community"]):
    @ctx.with_route_and_context("/info", method=HttpMethod.GET)
    async def info(
        self,
        ctx: ctx.InterfaceContext,
        community_id: t.Annotated[CommunityID, Query()],
    ) -> CommunityDictT:
        ctx.services.community_query.get_info()
