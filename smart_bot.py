import logging
from telegram import Update, Bot
from telegram.ext import Application, ContextTypes, ChatMemberHandler
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class SmartGroupFilterBot:
    def __init__(self, token: str):
        self.token = token
        self.bot = Bot(token=token)
        self.application = Application.builder().token(token).build()
        
        self.marketing_keywords = [
            'marketing', 'promotion', 'advertise', 'sales', 'business',
            'መሪጌታ', 'መርጌታ', 'መርገታ', 'market', 'promo', 
            'advertisement', 'sell', 'buy', 'commerce', 'trade'
        ]
        
        # Add real-time handler
        self.application.add_handler(
            ChatMemberHandler(
                self.chat_member_update, 
                ChatMemberHandler.MY_CHAT_MEMBER
            )
        )
    
    def contains_marketing_keyword(self, chat_title: str) -> bool:
        if not chat_title:
            return False
        chat_title_lower = chat_title.lower()
        return any(keyword.lower() in chat_title_lower for keyword in self.marketing_keywords)
    
    async def bulk_leave_existing_groups(self):
        """Leave all existing marketing groups on startup"""
        logger.info("🚀 Starting bulk cleanup of existing groups...")
        
        try:
            updates = await self.bot.get_updates()
            chats = set()
            
            for update in updates:
                if update.message and update.message.chat:
                    chat = update.message.chat
                    chats.add((chat.id, chat.title, chat.type))
                if update.my_chat_member and update.my_chat_member.chat:
                    chat = update.my_chat_member.chat
                    chats.add((chat.id, chat.title, chat.type))
            
            groups_left = 0
            for chat_id, chat_title, chat_type in chats:
                if chat_type in ['group', 'supergroup'] and self.contains_marketing_keyword(chat_title):
                    logger.warning(f"🚫 Leaving existing marketing group: '{chat_title}'")
                    try:
                        await self.bot.leave_chat(chat_id)
                        groups_left += 1
                        await asyncio.sleep(0.5)
                    except Exception as e:
                        logger.error(f"❌ Failed to leave '{chat_title}': {e}")
            
            logger.info(f"✅ Bulk cleanup completed! Left {groups_left} groups")
            
        except Exception as e:
            logger.error(f"❌ Error in bulk cleanup: {e}")
    
    async def chat_member_update(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle new group invitations in real-time"""
        try:
            if update.my_chat_member is None:
                return
                
            chat_member = update.my_chat_member
            chat = update.effective_chat
            new_status = chat_member.new_chat_member.status
            old_status = chat_member.old_chat_member.status
            
            if (old_status == 'left' and new_status in ['member', 'administrator']):
                if chat and chat.title:
                    logger.info(f"🤖 New group: '{chat.title}'")
                    
                    if self.contains_marketing_keyword(chat.title):
                        logger.warning(f"🚫 Auto-leaving: '{chat.title}'")
                        try:
                            await context.bot.send_message(
                                chat_id=chat.id,
                                text="🚫 Auto-leaving marketing groups. Bye! 👋"
                            )
                            await asyncio.sleep(1)
                        except:
                            pass
                        
                        await context.bot.leave_chat(chat.id)
                        logger.info(f"✅ Left: '{chat.title}'")
                    
        except Exception as e:
            logger.error(f"❌ Error: {e}")
    
    async def run(self):
        """Run bulk cleanup + real-time monitoring"""
        # First, clean up existing groups
        await self.bulk_leave_existing_groups()
        
        # Then start real-time monitoring
        logger.info("📡 Starting real-time group monitoring...")
        await self.application.run_polling(
            allowed_updates=Update.ALL_TYPES,
            drop_pending_updates=True
        )

async def main():
    BOT_TOKEN = os.getenv('BOT_TOKEN')
    
    if not BOT_TOKEN:
        logger.error("❌ BOT_TOKEN not found!")
        return
    
    bot = SmartGroupFilterBot(BOT_TOKEN)
    await bot.run()

if __name__ == "__main__":
    asyncio.run(main())