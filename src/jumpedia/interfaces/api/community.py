import typing as t

from fastapi import Query

from jumpedia.interfaces.api import ctx
from jumpedia.interfaces.api.base import BaseApiInterface
from jumpedia.interfaces.api.ctx.http_method import HttpMethod


class CommunityApiInterface(BaseApiInterface, prefix="/community", tags=["Community"]):
    @ctx.with_route_and_context("/info", method=HttpMethod.GET)
    async def info(
        self,
        ctx: ctx.ApiInterfaceContext,
        community_name: t.Annotated[str, Query()],
    ) -> ...: ...
