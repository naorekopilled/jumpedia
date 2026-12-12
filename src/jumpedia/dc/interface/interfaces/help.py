import discord
from discord import app_commands

from jumpedia.shared.domain.errors.business import UnknownCommand
from jumpedia.shared.domain.value_objects.string import Str
from jumpedia.shared.infrastructure import dc
from jumpedia.dc.interface import ctx
from jumpedia.dc.interface.interfaces.base import BaseInterface
from jumpedia.dc.interface.msg import messages
from jumpedia.dc.interface.msg.formatting import F
import typing as t

def get_commands() -> frozenset[str]:
    return frozenset(
        (cmd.qualified_name.lower())
        for cmd in dc.JumpediaBot.instance.tree.walk_commands()
        if not isinstance(cmd, app_commands.Group)
    )


def get_singular_to_plural_command_name() -> frozendict[str, str]:
    return frozendict(
        {
            str(cls.__cog_group_name__).lower(): str(
                cls.singular.__cog_group_name__
            ).lower()
            for cls in BaseInterface.__subclasses__()
            if cls.singular is not None
        }
    )


async def command_autocomplete(
    _: discord.Interaction, current: str
) -> list[app_commands.Choice[str]]:
    COMMANDS = get_commands()

    res: list[str] = []

    current = current.lower()

    for cmd in COMMANDS:
        if current == cmd:
            res.append(cmd)
            break

    for cmd in COMMANDS:
        if cmd.startswith(current):
            res.append(cmd)

    for cmd in COMMANDS:
        if current in cmd:
            res.append(cmd)

    return [
        app_commands.Choice(name=cmd, value=cmd)
        for cmd in tuple(dict.fromkeys(res))[:25]
    ]


class HelpInterface(BaseInterface, command_group_name="help"):
    @app_commands.command()
    @app_commands.autocomplete(command=command_autocomplete)
    @ctx.with_context()
    async def command(self, ctx: ctx.InterfaceContext, command: str) -> None:
        cmd = Str(command.lower())

        del command

        COMMANDS = get_commands()

        if str(cmd) not in COMMANDS:
            raise UnknownCommand(cmd)

        parts = tuple(str(cmd).split())

        assert len(parts) > 0

        page = get_singular_to_plural_command_name().get(parts[0]) or parts[0]

        link = f"https://docs.jumpedia.dev/commands/{page}"

        if len(parts) > 1:
            link += f"#{'-'.join(parts)}"

        await messages.info(
            ctx.interaction,
            t"Help For Command",
            t"Here is the help page for the command {F.string(str(cmd), short=False)}:\n"
            + t"{F.raw(link)}",
            send_kwargs={"suppress_embeds": True},
        )
