import logging
import textwrap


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

    import jumpedia.db.session
    from jumpedia.infrastructure.dc import JumpediaBot
    from jumpedia.infrastructure.env import ENV

    logger.info("Initializing Database...")
    jumpedia.db.session.init_db()

    bot = JumpediaBot()
    bot.run(ENV["DISCORD_TOKEN"])


if __name__ == "__main__":
    main()
