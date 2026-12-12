from discord import app_commands

from jumpedia.shared.domain.enums.concept import Concept
from jumpedia.shared.domain.value_objects.community import CommunityNameStr
from jumpedia.dc.interface import ctx
from jumpedia.dc.interface.interfaces.base import BaseInterface
from jumpedia.dc.interface.command import groups
from jumpedia.dc.interface.msg import messages
from jumpedia.dc.interface.msg.formatting import F


class ServerInterface(
    BaseInterface,
    command_group_name=groups.concept_to_command_group_name(
        Concept.SERVER, plural=False
    ),
):
    @app_commands.command()
    @ctx.with_context()
    async def link(
        self,
        ctx: ctx.InterfaceContext,
        community_name: str,
    ) -> None:
        community_entity = ctx.services.server.link(CommunityNameStr(community_name))

        await messages.success(
            ctx.interaction,
            t"Server Connected",
            t"The {F.format(Concept.SERVER)} was successfully linked to the {F.full_mention(community_entity)}!",
        )

    @app_commands.command()
    @ctx.with_context()
    async def unlink(
        self,
        ctx: ctx.InterfaceContext,
    ) -> None:
        community_entity = ctx.services.server.unlink()

        await messages.success(
            ctx.interaction,
            t"Server Disconnected",
            t"The {F.format(Concept.SERVER)} was successfully unlinked from the {F.full_mention(community_entity)}!",
        )
