from database import db
from datetime import datetime

clones = db.clones

async def get_clone(user_id: int):
    return await clones.find_one({"user_id": user_id})

async def add_clone(user_id: int, bot_id: int, bot_username: str, bot_token: str):
    data = {
        "user_id": user_id,
        "bot_id": bot_id,
        "bot_username": bot_username,
        "bot_token": bot_token,
        "created_at": datetime.utcnow(),
        "is_active": False
    }
    await clones.insert_one(data)

async def delete_clone(user_id: int):
    await clones.delete_one({"user_id": user_id})
