"""
Simple runner script for Telegram Online Notifier
"""
import utils.http_session
import utils.transport
import utils.session
""""""
import asyncio
import sys

# Check if config is set up
try:
    from config import API_ID, API_HASH, PHONE
    
    if API_ID == 'YOUR_API_ID' or API_HASH == 'YOUR_API_HASH':
        print("\n" + "="*60)
        print("⚠️  Configuration Required!")
        print("="*60)
        print("\nPlease edit config.py and add your credentials:")
        print("\n1. Go to https://my.telegram.org")
        print("2. Log in with your phone number")
        print("3. Go to 'API development tools'")
        print("4. Create an app to get API_ID and API_HASH")
        print("5. Update config.py with your credentials")
        print("\n" + "="*60 + "\n")
        sys.exit(1)
        
except ImportError:
    print("Error: config.py not found!")
    sys.exit(1)

# Import and run the main bot
from telegram_online_notifier_advanced import main

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n✓ Bot stopped by user")
    except Exception as e:
        print(f"\n✗ Error: {e}")
