from discord import app_commands

from jumpedia.shared.domain.enums.concept import Concept
from jumpedia.dc.interface import ctx
from jumpedia.dc.interface.interfaces.base import BaseInterface
from jumpedia.dc.interface.command import groups
from jumpedia.dc.interface.msg import messages
from jumpedia.dc.interface.msg.formatting import F


class ApiInterface(
    BaseInterface,
    command_group_name=groups.concept_to_command_group_name(Concept.API, plural=False),
):
    key_group = app_commands.Group(name="key", description="...")

    @key_group.command(name="create")
    @ctx.with_context(ephemeral=True)
    async def key_create(self, ctx: ctx.InterfaceContext) -> None:
        member, api_key = ctx.services.api.create_key()

        await messages.success(
            ctx.interaction,
            t"{F.format(Concept.API_KEY)} Created",
            t"The {F.format(Concept.API_KEY)} of the {F.full_mention(member)} is {F.string(api_key.key, short=False)}\n"
            + t"It will not be shown again!",
        )

    @key_group.command(name="nuke")
    @ctx.with_context(ephemeral=True)
    async def key_nuke(self, ctx: ctx.InterfaceContext) -> None:
        member = ctx.services.api.delete_key()

        await messages.success(
            ctx.interaction,
            t"{F.format(Concept.API_KEY)} Deleted",
            t"The {F.format(Concept.API_KEY)} of the {F.full_mention(member)} has been deleted (nuked) successfully! 💣",
        )
