import typing as t

from discord.ext import commands


class InterfaceMeta(commands.CogMeta):
    """CogMeta subclass to force a group name to be specified for all instances of this metaclass."""

    def __new__(
        mcls,
        name: str,
        bases: tuple[type, ...],
        namespace: dict[str, t.Any],
        *,
        command_group_name: str,
        singular: BaseInterface | None = None,
        **kwargs: t.Any,
    ):
        cls = super().__new__(
            mcls, name, bases, namespace, group_name=command_group_name, **kwargs
        )
        cls.singular = singular  # ty: ignore[missing-attribute]

        return cls


class BaseInterface(
    commands.GroupCog, metaclass=InterfaceMeta, command_group_name="base"
):
    singular: t.ClassVar[BaseInterface | None]

    def __init__(self, bot: commands.Bot) -> None:
        super().__init__()
        self.bot = bot
