import logging
from telegram import Bot
import asyncio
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

class BulkGroupLeaver:
    def __init__(self, token: str):
        self.token = token
        self.bot = Bot(token=token)
        
        # Keywords to filter (same as your list)
        self.marketing_keywords = [
            'marketing', 'promotion', 'advertise', 'sales', 'business',
            'መሪጌታ', 'መርጌታ', 'መርገታ', 'market', 'promo', 
            'advertisement', 'sell', 'buy', 'commerce', 'trade'
        ]
    
    def contains_marketing_keyword(self, chat_title: str) -> bool:
        """Check if chat title contains any marketing-related keywords"""
        if not chat_title:
            return False
        
        chat_title_lower = chat_title.lower()
        return any(keyword.lower() in chat_title_lower for keyword in self.marketing_keywords)
    
    async def get_all_chats(self):
        """Get all chats the bot is currently in"""
        try:
            # This gets updates which include chat information
            updates = await self.bot.get_updates()
            chats = set()
            
            for update in updates:
                if update.message and update.message.chat:
                    chats.add((update.message.chat.id, update.message.chat.title, update.message.chat.type))
                if update.my_chat_member and update.my_chat_member.chat:
                    chats.add((update.my_chat_member.chat.id, update.my_chat_member.chat.title, update.my_chat_member.chat.type))
            
            return list(chats)
        except Exception as e:
            logger.error(f"Error getting chats: {e}")
            return []
    
    async def leave_marketing_groups(self):
        """Leave all groups that contain marketing keywords"""
        logger.info("🔍 Scanning for marketing groups to leave...")
        
        chats = await self.get_all_chats()
        logger.info(f"📊 Found {len(chats)} chats")
        
        groups_left = 0
        
        for chat_id, chat_title, chat_type in chats:
            if chat_type in ['group', 'supergroup']:
                logger.info(f"Checking group: '{chat_title}' (Type: {chat_type})")
                
                if self.contains_marketing_keyword(chat_title):
                    logger.warning(f"🚫 Leaving marketing group: '{chat_title}'")
                    
                    try:
                        await self.bot.leave_chat(chat_id)
                        logger.info(f"✅ Successfully left: '{chat_title}'")
                        groups_left += 1
                        await asyncio.sleep(1)  # Rate limiting
                    except Exception as e:
                        logger.error(f"❌ Failed to leave '{chat_title}': {e}")
                else:
                    logger.info(f"✅ Keeping safe group: '{chat_title}'")
        
        logger.info(f"🎉 Completed! Left {groups_left} marketing groups")
    
    async def run_once(self):
        """Run one-time bulk group leaving"""
        await self.leave_marketing_groups()

# Run the bulk leaver
async def main():
    BOT_TOKEN = os.getenv('BOT_TOKEN')
    
    if not BOT_TOKEN:
        logger.error("❌ BOT_TOKEN not found!")
        return
    
    leaver = BulkGroupLeaver(BOT_TOKEN)
    await leaver.run_once()

if __name__ == "__main__":
    asyncio.run(main())