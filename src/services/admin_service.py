from pwdlib import PasswordHash
import db.adops as adops

HASHER = PasswordHash.recommended()

async def is_authenticated(password: str):
    """
    Determine if the provided password is correct
    """
    pw_hash = await adops.pw_hash()
    return HASHER.verify(password, pw_hash)

async def can_add_players():
    """
    Check if player addition is currently enabled
    """
    return await adops.can_add_players()

async def toggle_add_players():
    """
    Toggle the allow_player_creation app setting
    """
    return await adops.toggle_add_players()