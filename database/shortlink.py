from database import db

shortlinks = db.shortlinks

async def get_shortlink(chat_id: int):
    return await shortlinks.find_one({"chat_id": chat_id})

async def set_shortlink(chat_id: int, api: str, api_key: str):
    await shortlinks.update_one(
        {"chat_id": chat_id},
        {"$set": {
            "api": api,
            "api_key": api_key,
            "enabled": True
        }},
        upsert=True
    )

async def enable_shortlink(chat_id: int):
    await shortlinks.update_one(
        {"chat_id": chat_id},
        {"$set": {"enabled": True}},
        upsert=True
    )

async def disable_shortlink(chat_id: int):
    await shortlinks.update_one(
        {"chat_id": chat_id},
        {"$set": {"enabled": False}},
        upsert=True
    )

async def set_tutorial(chat_id: int, url: str):
    await shortlinks.update_one(
        {"chat_id": chat_id},
        {"$set": {"tutorial": url}},
        upsert=True
    )

async def remove_tutorial(chat_id: int):
    await shortlinks.update_one(
        {"chat_id": chat_id},
        {"$unset": {"tutorial": ""}}
    )
