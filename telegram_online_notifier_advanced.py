"""
Advanced Telegram Online Notifier using Telethon (MTProto)
This version can actually detect when users come online
"""
from telethon import TelegramClient, events
from telethon.tl.types import UserStatusOnline, UserStatusOffline
import asyncio
import logging
from plyer import notification
import sys

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Import config
try:
    from config import API_ID, API_HASH, PHONE
except ImportError:
    print("Error: config.py not found or incomplete!")
    print("Please create config.py with API_ID, API_HASH, and PHONE")
    sys.exit(1)

# Store user states
user_states = {}


def show_desktop_notification(title, message, timeout=10):
    """Show desktop notification"""
    try:
        notification.notify(
            title=title,
            message=message,
            app_name='Telegram Online Notifier',
            timeout=timeout
        )
    except Exception as e:
        logger.error(f"Failed to show notification: {e}")
        print(f"NOTIFICATION: {title} - {message}")


async def main():
    """Main function to run the client"""
    # Create the client
    client = TelegramClient('session_name', API_ID, API_HASH)
    
    await client.start(phone=PHONE)
    logger.info("Client started successfully")
    
    # Ask user for input
    print("\n" + "="*60)
    print("Telegram Online Notifier")
    print("="*60)
    user_input = input("\nEnter the user ID or username to monitor: ").strip()
    
    if not user_input:
        print("Error: No user ID/username provided!")
        return
    
    # Remove @ if present
    if user_input.startswith('@'):
        user_input = user_input[1:]
    
    # Try to convert to int if it's a user ID
    try:
        user_input = int(user_input)
    except ValueError:
        pass  # It's a username, keep as string
    
    # Get user entity
    try:
        entity = await client.get_entity(user_input)
        user_states[entity.id] = None
        username = entity.username or entity.first_name
        user_id_str = entity.id
        
        print(f"\n✓ Found user: {entity.first_name}")
        if entity.username:
            print(f"  Username: @{entity.username}")
        print(f"  User ID: {entity.id}")
        print(f"\nStarting to monitor...")
        
    except Exception as e:
        print(f"\n✗ Error: Could not find user '{user_input}'")
        print(f"  Details: {e}")
        return
    
    @client.on(events.UserUpdate)
    async def handler(event):
        """Handle user status updates"""
        user_id = event.user_id
        
        # Check if this is the monitored user
        if user_id not in user_states:
            return
        
        # Get user info
        user = await client.get_entity(user_id)
        display_name = f"@{user.username}" if user.username else user.first_name
        
        # Check status change
        if isinstance(event.status, UserStatusOnline):
            if user_states[user_id] != 'online':
                user_states[user_id] = 'online'
                message = f"{display_name} is now ONLINE!"
                
                print(f"\n{'='*60}")
                print(f"🟢 {message}")
                print(f"{'='*60}\n")
                
                # Show persistent desktop notification (stays until user goes offline)
                show_desktop_notification(
                    title="🟢 User Online!",
                    message=f"{display_name} is ONLINE - notification will stay until they go offline",
                    timeout=999999  # Very long timeout (stays visible)
                )
                
                # Send Telegram message to yourself
                await client.send_message('me', f"🟢 {message}")
                
        elif isinstance(event.status, UserStatusOffline):
            if user_states[user_id] != 'offline':
                user_states[user_id] = 'offline'
                message = f"{display_name} went offline"
                print(f"⚫ {message}")
                
                # Show notification that user went offline (this will replace the online notification)
                show_desktop_notification(
                    title="⚫ User Offline",
                    message=f"{display_name} is now offline",
                    timeout=5
                )
                
                # Send Telegram message
                await client.send_message('me', f"⚫ {message}")
    
    print("\n" + "="*60)
    print("✓ Monitoring active!")
    print("  You will receive desktop notifications when user comes online")
    print("  Press Ctrl+C to stop")
    print("="*60 + "\n")
    
    # Keep the client running
    await client.run_until_disconnected()


if __name__ == '__main__':
    asyncio.run(main())
