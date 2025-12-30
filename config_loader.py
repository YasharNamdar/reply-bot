"""
Loads and manages the configuration from the YAML file.
This makes it easy to update the bot's behavior without touching the code.
"""

import yaml
from typing import List, Dict, Any


def load_config(config_file: str = "config.yaml") -> Dict[str, Any]:
    """
    Load configuration from YAML file.
    
    Args:
        config_file: Path to the YAML configuration file
        
    Returns:
        Dictionary with bot configuration
    """
    with open(config_file, "r") as f:
        config = yaml.safe_load(f)
    return config


def get_users_to_monitor(config: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Get list of users the bot should monitor.
    
    Args:
        config: The configuration dictionary
        
    Returns:
        List of user configurations (only enabled ones)
    """
    users = config.get("users", [])
    # Filter to only enabled users
    return [user for user in users if user.get("enabled", True)]


def validate_config(config: Dict[str, Any]) -> bool:
    """
    Basic validation of the configuration.
    
    Args:
        config: The configuration dictionary
        
    Returns:
        True if valid, raises exception if not
    """
    if not config.get("bot_token") or config["bot_token"] == "YOUR_BOT_TOKEN_HERE":
        raise ValueError("❌ bot_token not set! Please get it from BotFather on Telegram")
    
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
