"""
Main Telegram bot - Monitors specified users and auto-replies with configured media.

How it works:
1. Bot receives a message in any chat
2. Checks if the message sender is in the user list
3. If yes and cooldown period has passed, replies with the configured media
4. Cooldown prevents spam - won't reply more than once per user per interval

To run:
    python bot.py
"""

import logging
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

from config_loader import load_config, get_users_to_monitor, validate_config
from user_tracker import UserTracker

# Set up logging - this shows what the bot is doing
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Load configuration
config = load_config("config.yaml")
validate_config(config)

# Initialize tracker for cooldowns
tracker = UserTracker()

# Create a dictionary for quick user lookup
USERS_BY_ID = {}
for user in get_users_to_monitor(config):
    USERS_BY_ID[user["user_id"]] = user


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Handle incoming messages. This function is called whenever someone sends a message.
    
    Args:
        update: Contains information about the message
        context: Provides access to bot capabilities
    """
    
    message = update.message
    user_id = message.from_user.id
    username = message.from_user.username or "Unknown"
    
    # Check if this user is in our list
    if user_id not in USERS_BY_ID:
        return  # Not a user we care about, ignore
    
    user_config = USERS_BY_ID[user_id]
    
    # Check if user is enabled
    if not user_config.get("enabled", True):
        return
    
    # Check cooldown - don't reply too frequently
    interval = user_config.get("reply_interval", 0)
    if not tracker.should_reply(user_id, interval):
        logger.info(f"⏱️  Skipping reply to {username} (still in cooldown)")
        return
    
    logger.info(f"📬 Message from {username} ({user_id}) - replying with {user_config['media_type']}")
    
    try:
        # Get the media file ID and type
        media_file_id = user_config["media_file_id"]
        media_type = user_config["media_type"]
        
        # Send the appropriate media type
        if media_type == "photo":
            await context.bot.send_photo(
                chat_id=message.chat_id,
                photo=media_file_id,
                caption=user_config.get("description")
            )
        
        elif media_type == "video":
            await context.bot.send_video(
                chat_id=message.chat_id,
                video=media_file_id,
                caption=user_config.get("description")
            )
        
        elif media_type == "document":
            await context.bot.send_document(
                chat_id=message.chat_id,
                document=media_file_id,
                caption=user_config.get("description")
            )
        
        elif media_type == "gif":
            await context.bot.send_animation(
                chat_id=message.chat_id,
                animation=media_file_id,
                caption=user_config.get("description")
            )
        
        elif media_type == "sticker":
            await context.bot.send_sticker(
                chat_id=message.chat_id,
                sticker=media_file_id
            )
        
        elif media_type == "video_note":
            await context.bot.send_video_note(
                chat_id=message.chat_id,
                video_note=media_file_id
            )
        
        else:
            logger.error(f"❌ Unknown media type: {media_type}")
    
    except Exception as e:
        logger.error(f"❌ Error sending media to {username}: {e}")


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Log errors caused by updates."""
    logger.error(f"⚠️  Update caused error: {context.error}")


def main():
    """Start the bot."""
    
    print("🤖 Telegram Reply Bot - Starting up...")
    print(f"👥 Monitoring {len(USERS_BY_ID)} users")
    
    # Create the bot application
    application = Application.builder().token(config["bot_token"]).build()
    
    # Add handler for all messages
    application.add_handler(MessageHandler(filters.ALL, handle_message))
    
    # Add error handler
    application.add_error_handler(error_handler)
    
    # Start the bot
    print("✅ Bot started! Press Ctrl+C to stop")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
