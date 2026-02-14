from pyrogram import Client, filters
from pyrogram.errors import AccessTokenInvalid
from database.clones import get_clone, add_clone

@Client.on_message(filters.command("clone") & filters.private)
async def clone_bot(client, message):
    user = message.from_user
    if not user:
        return

    user_id = user.id

    if len(message.command) != 2:
        return await message.reply_text(
            "❌ Usage:\n/clone <BOT_TOKEN>"
        )

    bot_token = message.command[1].strip()

    existing = await get_clone(user_id)
    if existing:
        return await message.reply_text(
            "⚠️ You already have a clone bot.\n"
            "Delete it before creating a new one."
        )

    status = await message.reply_text("🔍 Validating bot token...")

    try:
        test_bot = Client(
            name=f"clone_check_{user_id}",
            api_id=client.api_id,
            api_hash=client.api_hash,
            bot_token=bot_token,
            in_memory=True
        )

        await test_bot.start()
        me = await test_bot.get_me()
        await test_bot.stop()

    except AccessTokenInvalid:
        return await status.edit(
            "❌ Invalid bot token.\nCheck the token and try again."
        )

    except Exception as e:
        return await status.edit(
            f"❌ Clone failed:\n{e}"
        )

    await add_clone(
        user_id=user_id,
        bot_id=me.id,
        bot_username=me.username,
        bot_token=bot_token
    )

    await status.edit(
        "✅ Clone created successfully!\n\n"
        f"🤖 Bot: @{me.username}\n"
        f"🆔 Bot ID: {me.id}\n\n"
        "⚠️ Deployment is required to start this bot."
    )


# 🔴 REQUIRED FOR BOT STARTUP
async def restart_bots():
    return
