import logging
from telegram import Update
from telegram.ext import Application, ContextTypes, ChatMemberHandler
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class AutoLeaveBot:
    def __init__(self, token: str):
        self.token = token
        self.application = Application.builder().token(token).build()
        
        # Extended marketing keywords
        self.marketing_keywords = [
            'marketing', 'promotion', 'advertise', 'sales', 'business',
            'መሪጌታ', 'መርጌታ', 'መርገታ', 'market', 'promo', 
            'advertisement', 'sell', 'buy', 'commerce', 'trade',
            'affiliate', 'network', 'mlm', 'multi level', 'lead generation'
        ]
        
        # Add handler for when bot is added to groups
        self.application.add_handler(
            ChatMemberHandler(
                self.on_bot_added_to_group, 
                ChatMemberHandler.MY_CHAT_MEMBER
            )
        )
    
    def is_marketing_group(self, chat_title: str) -> bool:
        """Check if group title contains marketing keywords"""
        if not chat_title:
            return False
            
        chat_title_lower = chat_title.lower()
        for keyword in self.marketing_keywords:
            if keyword.lower() in chat_title_lower:
                logger.info(f"🔍 Keyword matched: '{keyword}' in '{chat_title}'")
                return True
        return False
    
    async def on_bot_added_to_group(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Automatically leave groups with marketing keywords"""
        try:
            if update.my_chat_member is None:
                return
                
            chat_member = update.my_chat_member
            chat = update.effective_chat
            new_status = chat_member.new_chat_member.status
            old_status = chat_member.old_chat_member.status
            
            logger.info(f"📊 Status change: {old_status} -> {new_status}")
            
            # Check if bot was just added to a group
            if old_status == 'left' and new_status in ['member', 'administrator']:
                if chat and chat.title:
                    group_name = chat.title
                    group_id = chat.id
                    
                    logger.info(f"🤖 Added to group: '{group_name}' (ID: {group_id})")
                    
                    # Check if it's a marketing group
                    if self.is_marketing_group(group_name):
                        logger.warning(f"🚫 Marketing group detected: '{group_name}'. Leaving...")
                        
                        # Optional: Send goodbye message
                        try:
                            await context.bot.send_message(
                                chat_id=group_id,
                                text="🚫 I automatically leave marketing-related groups. Goodbye! 👋"
                            )
                        except Exception as e:
                            logger.warning(f"⚠️ Could not send message: {e}")
                        
                        # Leave the group
                        await context.bot.leave_chat(group_id)
                        logger.info(f"✅ Successfully left: '{group_name}'")
                        
                    else:
                        logger.info(f"✅ Safe group: '{group_name}'. Staying.")
            
            # Log when bot is removed
            elif old_status in ['member', 'administrator'] and new_status == 'left':
                if chat and chat.title:
                    logger.info(f"📤 Removed from group: '{chat.title}'")
                    
        except Exception as e:
            logger.error(f"❌ Error: {e}")
    
    def run(self):
        """Start the bot"""
        logger.info("🚀 Starting Auto-Leave Bot...")
        logger.info("📡 Monitoring for group invitations...")
        logger.info(f"🔍 Watching for {len(self.marketing_keywords)} keywords")
        logger.info("💡 Add this bot to any group with marketing keywords to test")
        
        self.application.run_polling(
            allowed_updates=Update.ALL_TYPES,
            drop_pending_updates=True
        )

def main():
    # Get bot token
    BOT_TOKEN = os.getenv('BOT_TOKEN')
    
    if not BOT_TOKEN:
        logger.error("❌ BOT_TOKEN not found in .env file!")
        return
    
    # Validate token
    if ':' not in BOT_TOKEN:
        logger.error("❌ Invalid bot token format!")
        return
    
    try:
        # Create and run bot
        bot = AutoLeaveBot(BOT_TOKEN)
        bot.run()
    except Exception as e:
        logger.error(f"❌ Failed to start bot: {e}")

if __name__ == "__main__":
    main()