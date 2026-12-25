import asyncio
import logging
import os
import sys

from pyrogram import Client, idle

from config import Config

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
LOGGER = logging.getLogger(__name__)


def load_credentials() -> tuple[str, int, str]:
    """Validate required Telegram bot credentials from Config."""
    bot_token = getattr(Config, "BOT_TOKEN", None)
    api_id_raw = getattr(Config, "API_ID", None)
    api_hash = getattr(Config, "API_HASH", None)

    missing = [
        name
        for name, value in (
            ("BOT_TOKEN", bot_token),
            ("API_ID", api_id_raw),
            ("API_HASH", api_hash),
        )
        if not value
    ]
    if missing:
        LOGGER.error("Missing required Config values: %s", ", ".join(missing))
        sys.exit(1)

    try:
        api_id = int(str(api_id_raw).strip())
    except (TypeError, ValueError):
        LOGGER.error("Config.API_ID must be a valid integer, got: %r", api_id_raw)
        sys.exit(1)

    return str(bot_token).strip(), api_id, str(api_hash).strip()


async def main() -> None:
    bot_token, api_id, api_hash = load_credentials()

    plugins = dict(root="plugins") if os.path.isdir("plugins") else None
    if plugins is None:
        LOGGER.warning(
            "Directory 'plugins' not found. Bot will start without command handlers "
            "until your plugin .py files are added inside a 'plugins' folder."
        )

    bot = Client(
        "Master",
        bot_token=bot_token,
        api_id=api_id,
        api_hash=api_hash,
        sleep_threshold=120,
        plugins=plugins,
        workers=32,
    )

    started = False
    try:
        await bot.start()
        started = True
        bot_info = await bot.get_me()
        LOGGER.info("<--- @%s Started --->", bot_info.username)
        await idle()
    finally:
        if started:
            await bot.stop()
        LOGGER.info("<--- Bot Stopped --->")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        LOGGER.info("Shutdown complete.")
