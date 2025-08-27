# Import libraries
import os
import time
import sys
try:
    import requests
except ModuleNotFoundError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "requests"])
    import requests

try:
    from dotenv import load_dotenv
except ModuleNotFoundError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "python-dotenv"])
    from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv(override=True)
TOKEN = os.getenv('DISCORD_BOT_TOKEN')
SERVER_ID = os.getenv('DISCORD_SERVER_ID')

# Validate required environment variables
if not TOKEN:
    print("Error: DISCORD_BOT_TOKEN environment variable is required")
    print("Please check your .env file and try again.")
    exit(1)

if not SERVER_ID:
    print("Error: DISCORD_SERVER_ID environment variable is required")
    print("Please check your .env file and try again.")
    exit(1)


# Confirmation prompt
print(f"⚠️  WARNING: This will unban ALL banned users from server {SERVER_ID}")
confirm = input("Are you sure you want to continue? Type 'yes' to confirm: ")
if confirm.lower() != 'yes':
    print("Operation cancelled.")
    exit(0)

# Get all ban entries
print("Getting ban entries...")
resp = requests.get(f"https://discord.com/api/v9/guilds/{SERVER_ID}/bans", headers={
    "Authorization": f"Bot {TOKEN}",
    "User-Agent": "Unban Bot (https://www.reddit.com/r/discordapp/comments/1641uu9/how_to_unban_all_banned_users/, 1.0)"
})
if resp.status_code == 401:
    print("Failed to get ban entries (Unauthorized). Are you sure you entered the correct token?")
    exit()
elif resp.status_code == 403:
    print("Failed to get ban entries (Missing Permissions). Are you sure I have the 'Ban Members' permission?")
    exit()
elif resp.status_code == 400:
    print("Failed to get ban entries (Bad Request). Are you sure you entered a server ID?")
    exit()
elif resp.status_code != 200:
    print(f"An unknown error occurred! {resp.status_code}: {resp.text}")
    exit()
else:
    try:
        ban_entries = resp.json()
    except Exception as e:
        print(f"An exception occurred while trying to decode ban entries: {e}")
        exit()
    else:
        print(f"Successfully got {len(ban_entries)} ban entries!")


# Process unbans with better error handling
unbanned_count = 0
failed_count = 0

for i, ban_entry in enumerate(ban_entries, 1):
    user_id = ban_entry["user"]["id"]
    username = ban_entry["user"]["username"]
    
    print(f"[{i}/{len(ban_entries)}] Processing {username} ({user_id})...")
    
    try:
        resp = requests.delete(f"https://discord.com/api/v9/guilds/{SERVER_ID}/bans/{user_id}", headers={
            "Authorization": f"Bot {TOKEN}",
            "User-Agent": "Unban Bot (https://github.com/discord-unban-bot, 1.0)"
        })
        
        if resp.status_code == 204:
            print(f"✅ Successfully unbanned {username}")
            unbanned_count += 1
        elif resp.status_code == 404:
            print(f"⚠️  {username} was not banned or already unbanned")
        else:
            print(f"❌ Failed to unban {username}: {resp.status_code} - {resp.text}")
            failed_count += 1
            
        # Handle rate limiting
        if int(resp.headers.get("X-RateLimit-Remaining", 1)) < 1:
            seconds = float(resp.headers.get("X-RateLimit-Reset-After", 5))
            print(f"⏳ Rate limit reached. Waiting {seconds} seconds...")
            time.sleep(seconds)
            
    except requests.RequestException as e:
        print(f"❌ Network error while unbanning {username}: {e}")
        failed_count += 1
    except Exception as e:
        print(f"❌ Unexpected error while unbanning {username}: {e}")
        failed_count += 1


print("\n" + "="*50)
print("UNBAN OPERATION COMPLETE")
print("="*50)
print(f"✅ Successfully unbanned: {unbanned_count} users")
print(f"❌ Failed to unban: {failed_count} users")
print(f"📊 Total processed: {len(ban_entries)} ban entries")
print("="*50)