"""
Admin database operations
"""

from db.db import db

SETTINGS = "app_settings"
CONFIG_ID = "global_config"

async def pw_hash():
    settings = await db[SETTINGS].find_one({"_id": CONFIG_ID})
    return settings["admin_key"]

async def can_add_players() -> bool:
    settings = await db[SETTINGS].find_one({"_id": CONFIG_ID})
    return settings["allow_player_creation"]

async def toggle_add_players() -> bool:
    new_value = not await can_add_players()
    settings = db[SETTINGS]
    await settings.update_one(
            {"_id": CONFIG_ID},
            {"$set": {"allow_player_creation": new_value}}
        )
    return new_value