import telebot
from telebot.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
import requests
import time
import threading

TOKEN = "8699795750:AAHXMeciQgsdpmscgpVJBDHchbRH3gHnm8Q"
ADMIN_ID = 8961596390

bot = telebot.TeleBot(TOKEN)
user_accounts = {}

PEM = {
    "ok": '<tg-emoji emoji-id="5352694861990501856">✅</tg-emoji>',
    "no": '<tg-emoji emoji-id="5420130255174145507">❌</tg-emoji>',
    "warn": '<tg-emoji emoji-id="5336944168944047463">⚠️</tg-emoji>',
    "admin": '<tg-emoji emoji-id="5353032893096567467">📊</tg-emoji>',
    "user": '<tg-emoji emoji-id="5352861489541714456">👤</tg-emoji>',
    "file": '<tg-emoji emoji-id="5352721946054268944">📁</tg-emoji>',
    "rocket": '<tg-emoji emoji-id="5352597830089347330">🚀</tg-emoji>',
    "graph": '<tg-emoji emoji-id="5352877703043258544">📊</tg-emoji>',
    "money": '<tg-emoji emoji-id="5348469219761626211">💸</tg-emoji>',
    "gift": '<tg-emoji emoji-id="5420396762189831222">🎁</tg-emoji>',
    "msg": '<tg-emoji emoji-id="5337302974806922068">💬</tg-emoji>',
    "gear": '<tg-emoji emoji-id="5420155432272438703">⚙️</tg-emoji>',
    "link": '<tg-emoji emoji-id="5420517437885943844">🔗</tg-emoji>',
    "trash": '<tg-emoji emoji-id="5422557736330106570">🗑</tg-emoji>',
    "upload": '<tg-emoji emoji-id="5353001161878182134">📤</tg-emoji>',
    "world": '<tg-emoji emoji-id="5336972142066047577">🌐</tg-emoji>',
    "lock": '<tg-emoji emoji-id="5353022963132174959">🔐</tg-emoji>',
    "phone": '<tg-emoji emoji-id="5337132498965010628">📱</tg-emoji>',
    "num": '<tg-emoji emoji-id="5352862640592949843">🔢</tg-emoji>',
    "pin": '<tg-emoji emoji-id="5352922460897452503">📍</tg-emoji>',
    "star": '<tg-emoji emoji-id="5352552689983067014">✨</tg-emoji>',
    "hi": '<tg-emoji emoji-id="5353027129250453493">👋</tg-emoji>'
}

def create_mail_tm_account(user_id):
    try:
        domains = requests.get("https://api.mail.tm/domains").json()['hydra:member']
        domain = domains[0]['domain']
        username = f"user{user_id}{int(time.time())}"
        email = f"{username}@{domain}"
        password = f"Pass{user_id}123"
        requests.post("https://api.mail.tm/accounts", json={"address": email, "password": password})
        token = requests.post("https://api.mail.tm/token", json={"address": email, "password": password}).json()["token"]
        user_accounts[user_id] = {"email": email, "token": token, "last_msg_id": None}
        return email
    except:
        return None

def get_main_markup():
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row(
        KeyboardButton(f"{PEM['rocket']} Generate New / Delete"),
        KeyboardButton(f"{PEM['gear']} Refresh")
    )
    markup.row(
        KeyboardButton(f"{PEM['link']} Invite Friend"),
        KeyboardButton(f"{PEM['upload']} Share Bot")
    )
    return markup

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, f"{PEM['hi']} স্বাগতম! আপনার অস্থায়ী মেইল বট সচল আছে। নিচের বাটন ব্যবহার করুন:", parse_mode="HTML", reply_markup=get_main_markup())

@bot.message_handler(func=lambda message: message.text == f"{PEM['rocket']} Generate New / Delete")
def generate(message):
    email = create_mail_tm_account(message.from_user.id)
    if not email:
        bot.reply_to(message, f"{PEM['no']} মেল তৈরি করতে সমস্যা হয়েছে। আবার চেষ্টা করুন।", parse_mode="HTML")
        return
    markup = InlineKeyboardMarkup()
    markup.row(InlineKeyboardButton("Open in Browser ➡️", url="https://mail.tm/"))
    response_text = (
        f"{PEM['ok']} Your old email address has been successfully deleted\n\n"
        f"New temporary email address generated:\n\n"
        f"`{email}`"
    )
    bot.reply_to(message, response_text, parse_mode="Markdown", reply_markup=markup)

@bot.message_handler(func=lambda message: message.text == f"{PEM['gear']} Refresh")
def refresh(message):
    user_id = message.from_user.id
    if user_id not in user_accounts:
        bot.reply_to(message, f"{PEM['warn']} প্রথমে 'Generate New / Delete' বাটন থেকে একটি মেইল তৈরি করুন।", parse_mode="HTML")
        return
    try:
        headers = {"Authorization": f"Bearer {user_accounts[user_id]['token']}"}
        res = requests.get("https://api.mail.tm/messages", headers=headers).json()
        msgs = res.get("hydra:member", [])
        if not msgs:
            bot.reply_to(message, f"{PEM['msg']} আপনার ইনবক্স খালি। এখনো কোনো মেসেজ বা ওটিপি আসেনি।", parse_mode="HTML")
        else:
            msg = msgs[0]
            msg_id = msg['id']
            detail_res = requests.get(f"https://api.mail.tm/messages/{msg_id}", headers=headers).json()
            sender = detail_res.get('from', {}).get('address', 'Unknown')
            subject = detail_res.get('subject', 'No Subject')
            text_body = detail_res.get('text', detail_res.get('intro', 'No Content'))
            markup = InlineKeyboardMarkup()
            markup.row(InlineKeyboardButton("Open in Browser ➡️", url="https://mail.tm/"))
            msg_text = (
                f"{PEM['msg']} New email message\n\n"
                f"From: {sender}\n"
                f"Subject: {subject}\n\n"
                f"Message / OTP:\n{text_body}"
            )
            bot.reply_to(message, msg_text, parse_mode="Markdown", reply_markup=markup)
    except:
        bot.reply_to(message, f"{PEM['no']} ইনবক্স চেক করার সময় সমস্যা হয়েছে।", parse_mode="HTML")

@bot.message_handler(func=lambda message: message.text == f"{PEM['link']} Invite Friend")
def invite_friend(message):
    bot.reply_to(message, f"{PEM['link']} আপনার বন্ধুদের এই বট ব্যবহার করতে আমন্ত্রণ জানান!\n\nবটের ইউজারনাম: @YourBotUsername\nশেয়ার করুন এবং প্রতিটি আমন্ত্রণের জন্য {PEM['gift']} বিশেষ পুরস্কার পান!", parse_mode="HTML")

@bot.message_handler(func=lambda message: message.text == f"{PEM['upload']} Share Bot")
def share_bot(message):
    bot.reply_to(message, f"{PEM['upload']} বটটি শেয়ার করতে নিচের লিংকটি কপি করুন:\nhttps://t.me/YourBotUsername?start=invite\n\n{PEM['star']} যত বেশি শেয়ার করবেন, তত বেশি সুবিধা!", parse_mode="HTML")

@bot.message_handler(commands=['admin'])
def admin_panel(message):
    if message.from_user.id == ADMIN_ID:
        bot.reply_to(message, f"{PEM['admin']} অ্যাডমিন প্যানেল\nমোট সচল ইউজার: {len(user_accounts)}", parse_mode="HTML")
    else:
        bot.reply_to(message, f"{PEM['no']} আপনার এই কমান্ড ব্যবহারের অনুমতি নেই।", parse_mode="HTML")

def auto_checker():
    while True:
        for user_id, data in list(user_accounts.items()):
            try:
                headers = {"Authorization": f"Bearer {data['token']}"}
                res = requests.get("https://api.mail.tm/messages", headers=headers).json()
                msgs = res.get("hydra:member", [])
                if msgs and msgs[0]['id'] != data['last_msg_id']:
                    user_accounts[user_id]['last_msg_id'] = msgs[0]['id']
                    msg = msgs[0]
                    msg_id = msg['id']
                    detail_res = requests.get(f"https://api.mail.tm/messages/{msg_id}", headers=headers).json()
                    sender = detail_res.get('from', {}).get('address', 'Unknown')
                    subject = detail_res.get('subject', 'No Subject')
                    text_body = detail_res.get('text', detail_res.get('intro', 'No Content'))
                    markup = InlineKeyboardMarkup()
                    markup.row(InlineKeyboardButton("Open in Browser ➡️", url="https://mail.tm/"))
                    auto_msg = (
                        f"{PEM['msg']} New email message\n\n"
                        f"From: {sender}\n"
                        f"Subject: {subject}\n\n"
                        f"Message / OTP:\n{text_body}"
                    )
                    bot.send_message(user_id, auto_msg, parse_mode="Markdown", reply_markup=markup)
            except:
                pass
        time.sleep(5)

threading.Thread(target=auto_checker, daemon=True).start()
bot.infinity_polling()