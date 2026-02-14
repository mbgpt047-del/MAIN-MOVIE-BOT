# Don't Remove Credit @VJ_Bots
# Subscribe YouTube Channel For Amazing Bot @Tech_VJ
# Ask Doubt on telegram @KingVJ01

from datetime import datetime, timedelta

STATS_CACHE = {
    "data": None,
    "timestamp": None
}

STATS_CACHE_TTL = timedelta(minutes=5)  # change if you want

import os, string, logging, random, asyncio, time, datetime, re, sys, json, base64
from Script import script
from pyrogram import Client, filters, enums
from pyrogram.errors import ChatAdminRequired, FloodWait
from pyrogram.types import *
from database.ia_filterdb import col, sec_col, get_file_details, unpack_new_file_id, get_bad_files, db as vjdb, sec_db
from database.users_chats_db import db, delete_all_referal_users, get_referal_users_count, get_referal_all_users, referal_add_user
from database.join_reqs import JoinReqs
from info import *
from pyrogram.errors.exceptions.bad_request_400 import MessageTooLong, PeerIdInvalid
from utils import get_settings, pub_is_subscribed, get_size, is_subscribed, save_group_settings, temp, verify_user, check_token, check_verification, get_token, get_shortlink, get_tutorial, get_seconds
from database.connections_mdb import active_connection, mydb

@Client.on_message(filters.new_chat_members & filters.group)
async def save_group(bot, message):
    r_j_check = [u.id for u in message.new_chat_members]
    if temp.ME in r_j_check:
        if not await db.get_chat(message.chat.id):
            total=await bot.get_chat_members_count(message.chat.id)
            r_j = message.from_user.mention if message.from_user else "Anonymous" 
            await bot.send_message(LOG_CHANNEL, script.LOG_TEXT_G.format(message.chat.title, message.chat.id, total, r_j))       
            await db.add_chat(message.chat.id, message.chat.title)
        if message.chat.id in temp.BANNED_CHATS:
            # Inspired from a boat of a banana tree
            buttons = [[
                InlineKeyboardButton('Support', url=f'https://t.me/{SUPPORT_CHAT}')
            ]]
            reply_markup=InlineKeyboardMarkup(buttons)
            k = await message.reply(
                text='<b>CHAT NOT ALLOWED 🐞\n\nMy admins has restricted me from working here ! If you want to know more about it contact support..</b>',
                reply_markup=reply_markup,
            )
            try:
                await k.pin()
            except:
                pass
            await bot.leave_chat(message.chat.id)
            return
        buttons = [[
            InlineKeyboardButton('Sᴜᴘᴘᴏʀᴛ Gʀᴏᴜᴘ', url=f'https://t.me/{SUPPORT_CHAT}'),
            InlineKeyboardButton('Uᴘᴅᴀᴛᴇs Cʜᴀɴɴᴇʟ', url=CHNL_LNK)
        ],[
            InlineKeyboardButton("Bᴏᴛ Oᴡɴᴇʀ", url=OWNER_LNK)
        ]]
        reply_markup=InlineKeyboardMarkup(buttons)
        await message.reply_text(
            text=f"<b>Thankyou For Adding Me In {message.chat.title} ❣️\n\nIf you have any questions & doubts about using me contact support.</b>",
            reply_markup=reply_markup
        )
    else:
        settings = await get_settings(message.chat.id)
        if settings["welcome"]:
            for u in message.new_chat_members:
                if (temp.MELCOW).get('welcome') is not None:
                    try:
                        await (temp.MELCOW['welcome']).delete()
                    except:
                        pass
                button = [[
                    InlineKeyboardButton('Sᴜᴘᴘᴏʀᴛ Gʀᴏᴜᴘ', url=f'https://t.me/{SUPPORT_CHAT}'),
                    InlineKeyboardButton('Uᴘᴅᴀᴛᴇs Cʜᴀɴɴᴇʟ', url=CHNL_LNK)
                ],[
                    InlineKeyboardButton("Bᴏᴛ Oᴡɴᴇʀ", url=OWNER_LNK)
                ]]
                temp.MELCOW['welcome'] = await message.reply_text(
                    text=(script.MELCOW_ENG.format(u.mention, message.chat.title)),
                    reply_markup=InlineKeyboardMarkup(button),
                    parse_mode=enums.ParseMode.HTML
                )  
        if settings["auto_delete"]:
            await asyncio.sleep(600)
            await (temp.MELCOW['welcome']).delete()

@Client.on_message(filters.command('leave') & filters.user(ADMINS))
async def leave_a_chat(bot, message):
    if len(message.command) == 1:
        return await message.reply('Give me a chat id')
    chat = message.command[1]
    try:
        chat = int(chat)
    except:
        chat = chat
    try:
        buttons = [[
            InlineKeyboardButton('Support Group',url=f'https://t.me/{SUPPORT_CHAT}'),
            InlineKeyboardButton("Bᴏᴛ Oᴡɴᴇʀ", url=OWNER_LNK)
        ],[
            InlineKeyboardButton('Use Me Here', url=f'https://t.me/{SUPPORT_CHAT}')
        ]]
        reply_markup=InlineKeyboardMarkup(buttons)
        await bot.send_message(
            chat_id=chat,
            text='<b>Hello Friends, \nMy admin has told me to leave from group, so i go! If you wanna add me again contact my Support Group or My Owner</b>',
            reply_markup=reply_markup,
        )

        await bot.leave_chat(chat)
        await message.reply(f"left the chat `{chat}`")
    except Exception as e:
        await message.reply(f'Error - {e}')

@Client.on_message(filters.command('disable') & filters.user(ADMINS))
async def disable_chat(bot, message):
    if len(message.command) == 1:
        return await message.reply('Give me a chat id')
    r = message.text.split(None)
    if len(r) > 2:
        reason = message.text.split(None, 2)[2]
        chat = message.text.split(None, 2)[1]
    else:
        chat = message.command[1]
        reason = "No reason Provided"
    try:
        chat_ = int(chat)
    except:
        return await message.reply('Give Me A Valid Chat ID')
    cha_t = await db.get_chat(int(chat_))
    if not cha_t:
        return await message.reply("Chat Not Found In DB")
    if cha_t['is_disabled']:
        return await message.reply(f"This chat is already disabled:\nReason-<code> {cha_t['reason']} </code>")
    await db.disable_chat(int(chat_), reason)
    temp.BANNED_CHATS.append(int(chat_))
    await message.reply('Chat Successfully Disabled')
    try:
        buttons = [[
            InlineKeyboardButton('Support', url=f'https://t.me/{SUPPORT_CHAT}')
        ]]
        reply_markup=InlineKeyboardMarkup(buttons)
        await bot.send_message(
            chat_id=chat_, 
            text=f'<b>Hello Friends, \nMy admin has told me to leave from group so i go! If you wanna add me again contact my support group.</b> \nReason : <code>{reason}</code>',
            reply_markup=reply_markup)
        await bot.leave_chat(chat_)
    except Exception as e:
        await message.reply(f"Error - {e}")

@Client.on_message(filters.command('enable') & filters.user(ADMINS))
async def re_enable_chat(bot, message):
    if len(message.command) == 1:
        return await message.reply('Give me a chat id')
    chat = message.command[1]
    try:
        chat_ = int(chat)
    except:
        return await message.reply('Give Me A Valid Chat ID')
    sts = await db.get_chat(int(chat))
    if not sts:
        return await message.reply("Chat Not Found In DB !")
    if not sts.get('is_disabled'):
        return await message.reply('This chat is not yet disabled.')
    await db.re_enable_chat(int(chat_))
    temp.BANNED_CHATS.remove(int(chat_))
    await message.reply("Chat Successfully re-enabled")

from pyrogram.errors import UserIsBlocked, PeerIdInvalid, InputUserDeactivated

from datetime import datetime, timedelta
from pyrogram.errors import InputUserDeactivated

# ================= STATS CACHE =================
STATS_CACHE = {
    "data": None,
    "timestamp": None
}
STATS_CACHE_TTL = timedelta(minutes=5)


@Client.on_message(filters.command("stats") & filters.private)
async def get_stats(bot, message):
    if not message.from_user:
        return

    user_id = message.from_user.id
    if user_id not in ADMINS and user_id != OWNER_ID:
        return await message.reply_text("❌ You are not authorized to use this command.")

    now = datetime.utcnow()

    # ================= CACHE HIT =================
    if (
        STATS_CACHE["data"]
        and STATS_CACHE["timestamp"]
        and now - STATS_CACHE["timestamp"] < STATS_CACHE_TTL
    ):
        return await message.reply_text(
            STATS_CACHE["data"],
            disable_web_page_preview=True
        )

    rju = await message.reply_text("📊 Fetching stats...")

    try:
        # ================= USER COUNTS =================
        total_users = 0
        active_users = 0
        banned_users = 0
        deleted_users = 0

        users_cursor = await db.get_all_users()

        async for user in users_cursor:
            total_users += 1
            uid = user.get("id")

            # ⛔ DB-level banned users
            if user.get("ban_status", {}).get("is_banned"):
                banned_users += 1
                continue

            try:
                await bot.send_chat_action(uid, "typing")
                active_users += 1

            except InputUserDeactivated:
                deleted_users += 1

            except Exception:
                active_users += 1

        # ================= OTHER STATS =================
        totl_chats = await db.total_chat_count()
        filesp = col.count_documents({})

        stats = vjdb.command("dbStats")
        used_dbSize = (stats["dataSize"] / (1024 * 1024)) + (stats["indexSize"] / (1024 * 1024))
        free_dbSize = 512 - used_dbSize

        # ================= SINGLE DB MODE =================
        if not MULTIPLE_DATABASE:
            text = (
                "📊 <b>Bot Statistics</b>\n\n"
                f"👥 <b>Total Users:</b> <code>{total_users}</code>\n"
                f"✅ <b>Active Users:</b> <code>{active_users}</code>\n"
                f"⛔ <b>Banned Users:</b> <code>{banned_users}</code>\n"
                f"🗑 <b>Deleted Accounts:</b> <code>{deleted_users}</code>\n\n"
                f"💬 <b>Total Chats:</b> <code>{totl_chats}</code>\n"
                f"📁 <b>Total Files:</b> <code>{filesp}</code>\n\n"
                f"🗄 <b>DB Used:</b> <code>{round(used_dbSize, 2)} MB</code>\n"
                f"🆓 <b>DB Free:</b> <code>{round(free_dbSize, 2)} MB</code>"
            )

            STATS_CACHE["data"] = text
            STATS_CACHE["timestamp"] = now
            return await rju.edit_text(text, disable_web_page_preview=True)

        # ================= MULTI DB MODE =================
        totalsec = sec_col.count_documents({})

        stats2 = sec_db.command("dbStats")
        used_dbSize2 = (stats2["dataSize"] / (1024 * 1024)) + (stats2["indexSize"] / (1024 * 1024))
        free_dbSize2 = 512 - used_dbSize2

        stats3 = mydb.command("dbStats")
        used_dbSize3 = (stats3["dataSize"] / (1024 * 1024)) + (stats3["indexSize"] / (1024 * 1024))
        free_dbSize3 = 512 - used_dbSize3

        text = (
            "📊 <b>Bot Statistics</b>\n\n"
            f"👥 <b>Total Users:</b> <code>{total_users}</code>\n"
            f"✅ <b>Active Users:</b> <code>{active_users}</code>\n"
            f"⛔ <b>Banned Users:</b> <code>{banned_users}</code>\n"
            f"🗑 <b>Deleted Accounts:</b> <code>{deleted_users}</code>\n\n"
            f"💬 <b>Total Chats:</b> <code>{totl_chats}</code>\n"
            f"📁 <b>Total Files:</b> <code>{int(filesp) + int(totalsec)}</code>\n\n"
            f"🗄 <b>Main DB Used:</b> <code>{round(used_dbSize, 2)} MB</code>\n"
            f"🆓 <b>Main DB Free:</b> <code>{round(free_dbSize, 2)} MB</code>\n\n"
            f"🗄 <b>Secondary DB Used:</b> <code>{round(used_dbSize2, 2)} MB</code>\n"
            f"🆓 <b>Secondary DB Free:</b> <code>{round(free_dbSize2, 2)} MB</code>\n\n"
            f"🗄 <b>My DB Used:</b> <code>{round(used_dbSize3, 2)} MB</code>\n"
            f"🆓 <b>My DB Free:</b> <code>{round(free_dbSize3, 2)} MB</code>"
        )

        STATS_CACHE["data"] = text
        STATS_CACHE["timestamp"] = now

        await rju.edit_text(text, disable_web_page_preview=True)

    except Exception as e:
        await rju.edit_text(f"❌ Error: <code>{e}</code>")
        
            
@Client.on_message(filters.command('invite') & filters.user(ADMINS))
async def gen_invite(bot, message):
    if len(message.command) == 1:
        return await message.reply('Give me a chat id')
    chat = message.command[1]
    try:
        chat = int(chat)
    except:
        return await message.reply('Give Me A Valid Chat ID')
    try:
        link = await bot.create_chat_invite_link(chat)
    except ChatAdminRequired:
        return await message.reply("Invite Link Generation Failed, Iam Not Having Sufficient Rights")
    except Exception as e:
        return await message.reply(f'Error {e}')
    await message.reply(f'Here is your Invite Link {link.invite_link}')

@Client.on_message(filters.command('ban') & filters.user(ADMINS))
async def ban_a_user(bot, message):
    if len(message.command) == 1:
        return await message.reply('Give me a user id / username')
    r = message.text.split(None)
    if len(r) > 2:
        reason = message.text.split(None, 2)[2]
        chat = message.text.split(None, 2)[1]
    else:
        chat = message.command[1]
        reason = "No reason Provided"
    try:
        chat = int(chat)
    except:
        pass
    try:
        k = await bot.get_users(chat)
    except PeerIdInvalid:
        return await message.reply("This is an invalid user, make sure ia have met him before.")
    except IndexError:
        return await message.reply("This might be a channel, make sure its a user.")
    except Exception as e:
        return await message.reply(f'Error - {e}')
    else:
        jar = await db.get_ban_status(k.id)
        if jar['is_banned']:
            return await message.reply(f"{k.mention} is already banned\nReason: {jar['ban_reason']}")
        await db.ban_user(k.id, reason)
        temp.BANNED_USERS.append(k.id)
        await message.reply(f"Successfully banned {k.mention}")
    
@Client.on_message(filters.command('unban') & filters.user(ADMINS))
async def unban_a_user(bot, message):
    if len(message.command) == 1:
        return await message.reply('Give me a user id / username')
    r = message.text.split(None)
    if len(r) > 2:
        reason = message.text.split(None, 2)[2]
        chat = message.text.split(None, 2)[1]
    else:
        chat = message.command[1]
        reason = "No reason Provided"
    try:
        chat = int(chat)
    except:
        pass
    try:
        k = await bot.get_users(chat)
    except PeerIdInvalid:
        return await message.reply("This is an invalid user, make sure ia have met him before.")
    except IndexError:
        return await message.reply("Thismight be a channel, make sure its a user.")
    except Exception as e:
        return await message.reply(f'Error - {e}')
    else:
        jar = await db.get_ban_status(k.id)
        if not jar['is_banned']:
            return await message.reply(f"{k.mention} is not yet banned.")
        await db.remove_ban(k.id)
        temp.BANNED_USERS.remove(k.id)
        await message.reply(f"Successfully unbanned {k.mention}")
    
from pyrogram.errors import MessageTooLong, UserIsBlocked, PeerIdInvalid, InputUserDeactivated

@Client.on_message(filters.command("users") & filters.private)
async def list_users(bot, message):
    # 🔒 STRICT ADMIN CHECK
    if not message.from_user:
        return

    user_id = message.from_user.id
    if user_id not in ADMINS and user_id != OWNER_ID:
        return await message.reply_text("❌ You are not authorized to use this command.")

    status_msg = await message.reply_text("📊 Fetching users list...")

    users_cursor = await db.get_all_users()

    active_users = []
    blocked_users = []

    index_active = 1
    index_blocked = 1

    async for user in users_cursor:
        uid = user.get("id")
        name = user.get("name") or "Unknown User"

        # Clean name
        name = name.replace("<", "").replace(">", "")

        user_line = (
            f"{name} — "
            f"<a href='tg://user?id={uid}'>User</a>\n"
            f"ID: <code>{uid}</code>"
        )

        # 🔴 DB-level banned users
        if user.get("ban_status", {}).get("is_banned"):
            blocked_users.append(f"{index_blocked}. {user_line}")
            index_blocked += 1
            continue

        # 🟢 Try to detect blocked users (safe ping)
        try:
            await bot.send_chat_action(uid, "typing")
            active_users.append(f"{index_active}. {user_line}")
            index_active += 1
        except (UserIsBlocked, PeerIdInvalid, InputUserDeactivated):
            blocked_users.append(f"{index_blocked}. {user_line}")
            index_blocked += 1
        except Exception:
            # Unknown error → assume active (do not misclassify)
            active_users.append(f"{index_active}. {user_line}")
            index_active += 1

    # 🧾 BUILD FINAL OUTPUT
    text = "👥 <b>USERS REPORT</b>\n\n"

    text += f"✅ <b>Active Users</b> (Total: {len(active_users)})\n\n"
    text += "\n\n".join(active_users) if active_users else "No active users found."

    text += "\n\n🚫 <b>Blocked / Banned Users</b> (Total: {})\n\n".format(len(blocked_users))
    text += "\n\n".join(blocked_users) if blocked_users else "No blocked users found."

    try:
        await status_msg.edit_text(text, disable_web_page_preview=True)
    except MessageTooLong:
        with open("users_report.txt", "w", encoding="utf-8") as f:
            f.write(text)

        await message.reply_document(
            "users_report.txt",
            caption="📄 Users Report (Active & Blocked)"
        )
        await status_msg.delete()

from pyrogram import Client, filters
from pyrogram.errors import InputUserDeactivated

@Client.on_message(filters.command("cleanup_deleted") & filters.user(ADMINS))
async def cleanup_deleted(bot, message):
    status = await message.reply_text("🧹 Cleaning deleted accounts...")

    checked = 0
    deleted = 0

    users = await db.get_all_users()

    async for user in users:
        checked += 1
        user_id = user.get("id")

        try:
            # This fails only for deleted accounts
            await bot.get_users(user_id)

        except InputUserDeactivated:
            await db.delete_user(user_id)
            deleted += 1

        except Exception:
            # Ignore blocked / privacy / flood errors
            pass

    await status.edit_text(
        "🧹 <b>Cleanup Completed</b>\n\n"
        f"👥 <b>Users checked:</b> <code>{checked}</code>\n"
        f"🗑 <b>Deleted accounts removed:</b> <code>{deleted}</code>"
    )

@Client.on_message(filters.command('chats') & filters.user(ADMINS))
async def list_chats(bot, message):
    raju = await message.reply('Getting List Of chats')
    chats = await db.get_all_chats()
    out = "Chats Saved In DB Are:\n\n"
    async for chat in chats:
        out += f"**Title:** `{chat['title']}`\n**- ID:** `{chat['id']}`"
        if chat['chat_status']['is_disabled']:
            out += '( Disabled Chat )'
        out += '\n'
    try:
        await raju.edit_text(out)
    except MessageTooLong:
        with open('chats.txt', 'w+') as outfile:
            outfile.write(out)
        await message.reply_document('chats.txt', caption="List Of Chats")










