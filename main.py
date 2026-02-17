import telebot
import requests
import re
from flask import Flask
from threading import Thread

# --- إعداد خادم الويب لإبقاء البوت مستيقظاً ---
app = Flask('')
@app.route('/')
def home():
    return "Bot is Running!"

def run():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

# --- كود البوت الأساسي ---
API_TOKEN = '7896824708:AAG-yludiOLPt2crRVzqtT79i4dbsgH2kfQ'
bot = telebot.TeleBot(API_TOKEN)

STAR_PRICE_USD = 0.016
EXCHANGE_RATES = {"EGP": 50.0, "SAR": 3.75, "IQD": 1310.0, "KWD": 0.31}

def get_coin_data(symbol, amount=1.0):
    try:
        symbol = symbol.upper()
        url = f"https://api.binance.com/api/v3/ticker/24hr?symbol={symbol}USDT"
        data = requests.get(url).json()
        if "lastPrice" in data:
            price = float(data['lastPrice'])
            total_usd = price * amount
            change = float(data['priceChangePercent'])
            res = {k: total_usd * v for k, v in EXCHANGE_RATES.items()}
            emoji = "🚀" if change >= 0 else "🔻"
            msg = (f"🪙 *تحليل القيمة | {amount} {symbol}*\n━━━━━━━━━━━━━━━\n"
                   f"💵 *بالدولار:* `${total_usd:,.2f}`\n{emoji} *التغير:* `{change}%` \n━━━━━━━━━━━━━━━\n"
                   f"🇪🇬 `{res['EGP']:,.2f} EGP` | 🇸🇦 `{res['SAR']:,.2f} SAR` \n"
                   f"🇮🇶 `{res['IQD']:,.0f} IQD` | 🇰🇼 `{res['KWD']:,.3f} KWD` \n━━━━━━━━━━━━━━━\n"
                   f"⚙️ *سعر الوحدة:* `${price:,.2f}`")
            logo = f"https://raw.githubusercontent.com/spothq/cryptocurrency-icons/master/128/color/{symbol.lower()}.png"
            return msg, logo
        return None, None
    except: return None, None

@bot.message_handler(func=lambda message: True)
def handle_all(message):
    text = message.text.strip().lower()
    if "⭐" in text or "🌟" in text:
        nums = re.findall(r"(\d+)", text)
        if nums:
            amt = int(nums[0])
            total_usd = amt * STAR_PRICE_USD
            msg = (f"🌟 *حاسبة النجوم*\n━━━━━━━━━━━━━━━\n🔢 *العدد:* `{amt}`\n💵 *بالدولار:* `${total_usd:,.2f}`\n"
                   f"🇪🇬 `{total_usd*50:,.2f} EGP` | 🇮🇶 `{total_usd*1310:,.0f} IQD`")
            bot.reply_to(message, msg, parse_mode='Markdown')
            return

    match = re.match(r"([0-9.]+)?([a-z]+)\.?", text.replace(" ", ""))
    if match:
        amt = float(match.group(1)) if match.group(1) else 1.0
        coin = match.group(2)
        cap, logo = get_coin_data(coin, amt)
        if cap:
            try: bot.send_photo(message.chat.id, photo=logo, caption=cap, parse_mode='Markdown')
            except: bot.send_message(message.chat.id, cap, parse_mode='Markdown')

if __name__ == "__main__":
    keep_alive()
    bot.infinity_polling()
