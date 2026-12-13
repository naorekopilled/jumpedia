import asyncio
import logging
import textwrap

from jumpedia.dc.core.bot import JumpediaBot
from jumpedia.shared.infrastructure.env import ENV
from jumpedia.shared.infrastructure.repository.db import session


def _setup_logging() -> logging.Logger:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s.%(msecs)03d %(levelname)s %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    return logging.getLogger(__name__)


def main() -> None:
    print(
        textwrap.dedent("""
        Before starting, please consider the following infos first!
                          
        1. Jumpedia is currently only desgined to run in one process at a time. 
           It has no internal locks and relies on that commands do not happen at the
           same time. If multiple processes were to run at the same time, it COULD lead
           to corruption due to dirty database reads and writes.
    """)
    )

    logger = _setup_logging()

    logger.info("Initializing Database...")

    session.init_db()

    asyncio.run(start())

async def start():
    async with JumpediaBot.INSTANCE as bot: 
        await asyncio.gather(
            bot.start(ENV["DISCORD_TOKEN"]),
            # api comes here
        )

if __name__ == "__main__":
    main()
