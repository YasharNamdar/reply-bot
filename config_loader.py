import os
import yaml
from typing import List, Dict, Any
from dotenv import load_dotenv

# Load environment variables from .env file (if it exists)
load_dotenv()


def load_config(config_file: str = "config.yaml") -> Dict[str, Any]:

    with open(config_file, "r") as f:
        config = yaml.safe_load(f)
    
    # Override bot_token from environment variable if it exists
    # This allows secure deployment without hardcoding the token
    bot_token_from_env = os.getenv("BOT_TOKEN")
    if bot_token_from_env:
        config["bot_token"] = bot_token_from_env
    
    return config


def get_users_to_monitor(config: Dict[str, Any]) -> List[Dict[str, Any]]:

    users = config.get("users", [])
    # Filter to only enabled users
    return [user for user in users if user.get("enabled", True)]


def validate_config(config: Dict[str, Any]) -> bool:

    if not config.get("bot_token"):
        raise ValueError("❌ BOT_TOKEN not set! Set it in .env file or environment variable")
    
    if not config.get("users"):
        raise ValueError("❌ No users configured!")
    
    for user in config["users"]:
        if "user_id" not in user:
            raise ValueError("❌ Each user must have a user_id")
        if "media_type" not in user:
            raise ValueError(f"❌ User {user['user_id']} missing media_type")
        if "media_file_id" not in user:
            raise ValueError(f"❌ User {user['user_id']} missing media_file_id")
    
    return True
