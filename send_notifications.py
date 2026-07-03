import asyncio

from telegram import Bot

import config


async def send_daily_digest(new_jobs, reposted_jobs):
    bot = Bot(token=config.TELEGRAM_BOT_TOKEN)
    if not new_jobs and not reposted_jobs:
        await bot.send_message(
            config.TELEGRAM_CHAT_ID, "No new high‑match jobs or reposts today."
        )
        return

    msg = "🎯 *Your Daily Job Update*\n\n"

    if new_jobs:
        msg += "*🆕 New Top Matches*\n"
        for i, job in enumerate(new_jobs, 1):
            _, title, company, link, score, reason = job
            msg += f"{i}. *{title}* at {company} (Score: {score})\n"
            msg += f"   _{reason}_\n"
            if link:
                msg += f"   [View Job]({link})\n"
            msg += "\n"

    if reposted_jobs:
        msg += "*🔁 Reposted Jobs (still open)*\n"
        for i, job in enumerate(reposted_jobs, 1):
            _, title, company, link, score, reason, repost_count = job
            msg += f"{i}. *{title}* at {company} (Score: {score}, reposted {repost_count}x)\n"
            if link:
                msg += f"   [View Job]({link})\n"
            msg += "\n"

    await bot.send_message(
        config.TELEGRAM_CHAT_ID,
        msg,
        parse_mode="Markdown",
        disable_web_page_preview=True,
    )
