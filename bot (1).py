import telebot
from telebot.types import ReplyKeyboardMarkup
import json
import os

# ===== CONFIG =====
BOT_TOKEN = "8302522807:AAGnqQCQjx3jSUZ8WNdZoGKg2BHaYr1DN74"  # Replace with your bot token
ADMIN_ID = 7541411601        # Replace with your Telegram ID
BOT_USERNAME = "@tehkenbot?"   # Replace with your bot's username

bot = telebot.TeleBot(BOT_TOKEN)

# ===== DATA STORAGE =====
# Load users from JSON or initialize
if os.path.exists("users.json"):
    with open("users.json", "r") as f:
        users = json.load(f)
else:
    users = {}

# Ensure admin exists
if str(ADMIN_ID) not in users:
    users[str(ADMIN_ID)] = {"points": 0, "referrer": None, "approved": True}

# Save users to JSON
def save_users():
    with open("users.json", "w") as f:
        json.dump(users, f)

# ===== MAIN MENU FUNCTION =====
def show_main_menu(user_id):
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add("▶️ Play Game", "📜 How to Play")
    keyboard.add("💰 Balance", "👥 Invite Friends")
    bot.send_message(user_id, "🎮 Choose an option:", reply_markup=keyboard)

# ===== START HANDLER =====
@bot.message_handler(commands=['start'])
def start(message):
    user_id = str(message.from_user.id)
    args = message.text.split()

    # Already registered
    if user_id in users:
        show_main_menu(user_id)
        return

    # Must join via referral
    if len(args) < 2:
        bot.send_message(message.chat.id,
            f"❌ You must be invited by someone to join.\n"
            f"Ask your friend for their referral link:\nhttps://t.me/{BOT_USERNAME}?start={ADMIN_ID}"
        )
        return

    # Referral ID
    referrer_id = str(args[1])
    if referrer_id not in users:
        bot.send_message(message.chat.id, "❌ Invalid referral. Make sure your inviter is approved.")
        return

    # Save new user as pending
    users[user_id] = {"points": 0, "referrer": referrer_id, "approved": False}
    save_users()

    # Notify user
    bot.send_message(user_id, "👋 Welcome! Your account is pending admin approval.")

    # Notify admin
    bot.send_message(
        ADMIN_ID,
        f"🆕 New referral request\nUser ID: {user_id}\nInvited by: {referrer_id}\nApprove with /approve {user_id}"
    )

    show_main_menu(user_id)

# ===== ADMIN APPROVAL =====
@bot.message_handler(commands=['approve'])
def approve_user(message):
    if message.from_user.id != ADMIN_ID:
        bot.send_message(message.chat.id, "❌ You are not allowed to approve users.")
        return

    try:
        user_id = str(message.text.split()[1])
        users[user_id]["approved"] = True

        # Give point to referrer
        referrer = users[user_id]["referrer"]
        if referrer and referrer in users:
            users[referrer]["points"] += 1
            bot.send_message(referrer, "🎉 Your referral was approved! +1 point!")

        # Notify user
        bot.send_message(user_id, "✅ You have been approved! You can now play the game.")
        bot.send_message(message.chat.id, f"✅ User {user_id} approved successfully!")
        save_users()

    except:
        bot.send_message(message.chat.id, "❌ Invalid command. Use /approve <user_id>")

# ===== BALANCE CHECK =====
@bot.message_handler(func=lambda m: m.text == "💰 Balance")
def check_balance(message):
    user_id = str(message.from_user.id)
    user = users.get(user_id)
    if not user:
        bot.send_message(message.chat.id, "❌ You are not registered yet.")
        return
    if not user["approved"]:
        bot.send_message(message.chat.id, "⏳ Your account is pending admin approval.")
        return
    bot.send_message(message.chat.id, f"💰 Your Points: {user['points']}")

# ===== INVITE FRIENDS =====
@bot.message_handler(func=lambda m: m.text == "👥 Invite Friends")
def invite_friends(message):
    user_id = str(message.from_user.id)
    user = users.get(user_id)
    if not user or not user["approved"]:
        bot.send_message(user_id, "⏳ You must be approved before inviting friends.")
        return
    bot.send_message(
        user_id,
        f"👥 Invite friends using this link:\n"
        f"https://t.me/{BOT_USERNAME}?start={user_id}\n\n"
        "⚠️ Points are added only after admin approval."
    )

# ===== HOW TO PLAY =====
@bot.message_handler(func=lambda m: m.text == "📜 How to Play")
def how_to_play(message):
    bot.send_message(
        message.chat.id,
        "📝 How to Play:\n"
        "1️⃣ Join via an invite link.\n"
        "2️⃣ Wait for admin approval.\n"
        "3️⃣ Earn points when your referrals are approved.\n"
        "4️⃣ Check your points with 💰 Balance.\n"
        "5️⃣ Invite friends using 👥 Invite Friends.\n"
    )

# ===== PLAY GAME (placeholder) =====
@bot.message_handler(func=lambda m: m.text == "▶️ Play Game")
def play_game(message):
    user_id = str(message.from_user.id)
    user = users.get(user_id)
    if not user or not user["approved"]:
        bot.send_message(message.chat.id, "⏳ You must be approved before playing.")
        return
    bot.send_message(message.chat.id, "🎮 Game logic will go here! For now, enjoy your points!")

# ===== RUN BOT =====
bot.infinity_polling()
