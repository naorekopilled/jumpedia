import logging
import sys
import typing as t

import discord
from discord.ext import commands

from jumpedia.dc.interface.interfaces.base import BaseInterface

logger = logging.getLogger(__name__)


class JumpediaBot(commands.Bot):
    _instance: t.ClassVar[t.Self | None] = None

    def __new__(cls) -> t.Self:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        if getattr(self, "_initialized", False):
            return

        self._initialized = True

        intents = discord.Intents.default()

        super().__init__(
            command_prefix="fbjhkwefhjbwhjfewhjkfweh",
            intents=intents,
        )

    async def setup_hook(self) -> None:
        logger.info("Loading interfaces...")

        for cog_cls in BaseInterface.__subclasses__():
            logger.info(f"Loading interface {cog_cls.__name__}...")
            await self.add_cog(cog_cls(self))

        logger.info("All interfaces loaded!")

    async def on_ready(self) -> None:
        await self.tree.sync()
        await self.wait_until_ready()

        logger.info("")
        logger.info("---------- Running ----------")

        if self.user is None:
            logger.critical("Not logged in!")
            sys.exit()

        logger.info(f"Logged in as {self.user} ({self.user.id})")
