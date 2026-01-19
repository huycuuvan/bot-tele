import os
import requests
import logging
import asyncio
from telethon import TelegramClient, events
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

import threading
from web_server import run_server, is_service_active
from sheet_utils import sheet_manager

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Environment variables
API_ID = os.getenv('API_ID')
API_HASH = os.getenv('API_HASH')
PHONE = os.getenv('PHONE')
N8N_WEBHOOK_URL = os.getenv('N8N_WEBHOOK_URL')

if not all([API_ID, API_HASH, PHONE, N8N_WEBHOOK_URL]):
    logger.error("Missing environment variables. Please check your .env file.")
    exit(1)

# Initialize Telethon Client
client = TelegramClient('userbot_session', int(API_ID), API_HASH)

@client.on(events.NewMessage(incoming=True))
async def handle_new_message(event):
    # Ignore messages from bots or channels if you only want user-to-user
    if event.is_group or event.is_channel:
        return

    # 1. Check Global Service Status
    if not is_service_active():
        # logger.info("Service is globally disabled. Ignoring message.")
        return

    sender = await event.get_sender()
    if not sender:
        return

    sender_id = event.sender_id
    
    # 2. Check User Permission via Sheet
    if not sheet_manager.check_permission(sender_id):
        logger.info(f"User {sender_id} is not 'active' in the sheet. Ignoring.")
        return

    message_text = event.message.message
    
    logger.info(f"New message from {sender_id}: {message_text}")

    # Prepare data for n8n
    payload = {
        "sender_id": sender_id,
        "sender_username": getattr(sender, 'username', 'N/A'),
        "sender_name": f"{getattr(sender, 'first_name', '')} {getattr(sender, 'last_name', '')}".strip(),
        "message": message_text,
        "chat_id": event.chat_id
    }

    try:
        # Forward to n8n
        response = requests.post(N8N_WEBHOOK_URL, json=payload, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            # Debug: Log the full response to see structure
            logger.info(f"DEBUG: Full response from n8n: {result}")
            
            # Try to find 'reply' in different places
            reply_text = result.get('reply')
            if not reply_text:
                # Fallback: Check if it's inside 'body' (common n8n structure)
                reply_text = result.get('body', {}).get('reply')

            if reply_text:
                logger.info(f"Sending reply to {sender_id}: {reply_text}")
                await event.reply(reply_text)
            else:
                logger.info("n8n processed the message but no 'reply' field was found. Check the DEBUG log above.")
        else:
            logger.error(f"n8n webhook returned error code: {response.status_code}")
            logger.error(f"Response content: {response.text}")
            
    except Exception as e:
        logger.error(f"Error communicating with n8n: {e}")

async def main():
    # Start Web Server in a separate thread
    web_thread = threading.Thread(target=run_server, daemon=True)
    web_thread.start()
    port = os.environ.get('PORT', 1309)
    logger.info(f"Web Dashboard running at http://localhost:{port}")

    logger.info("Starting Telegram Userbot...")
    await client.start(phone=PHONE)
    logger.info("Userbot is running and listening for messages.")
    await client.run_until_disconnected()

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user.")
