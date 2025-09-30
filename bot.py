from telegram.ext import Application
from apscheduler.schedulers.background import BackgroundScheduler
import requests
from bs4 import BeautifulSoup
import asyncio
import re
from thefuzz import process

TOKEN = "8090961946:AAFQJCXmJIBw_W7OS4ruW7Wic8bN_YT09Gs"   # BotFather’dan aldığın token
CHAT_ID = 533851474         # @userinfobot ile kendi chat id

def clean_price(text):
    # "7.299,00 TL" -> "7299"
    num = re.sub(r"[^\d]", "", text)  # sadece rakam
    return num

# Vatan Bilgisayar
def get_vatan_vivo():
    url = "https://www.vatanbilgisayar.com/vivo/cep-telefonu-modelleri/"
    r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
    soup = BeautifulSoup(r.text, "lxml")
    products = {}
    for item in soup.select(".product-list .product-list__content")[:10]:
        name_tag = item.select_one(".product-list__product-name")
        price_tag = item.select_one(".product-list__price")
        if name_tag and price_tag:
            name = name_tag.get_text(strip=True)
            price = clean_price(price_tag.get_text(strip=True))
            products[name] = price
    return products

# MediaMarkt
def get_mm_vivo():
    url = "https://www.mediamarkt.com.tr/tr/category/vivo-telefon-838510.html"
    r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
    soup = BeautifulSoup(r.text, "lxml")
    products = {}
    for item in soup.select("div.product-wrapper")[:10]:
        name_tag = item.select_one("h2 a")
        price_tag = item.select_one(".price")
        if name_tag and price_tag:
            name = name_tag.get_text(strip=True)
            price = clean_price(price_tag.get_text(strip=True))
            products[name] = price
    return products

async def send_prices(app):
    vatan = get_vatan_vivo()
    mm = get_mm_vivo()

    msg = "📱 Vivo Telefon Fiyatları\n\n"

    for v_model, v_price in vatan.items():
        # MediaMarkt’taki en yakın eşleşmeyi bul
        match, score = process.extractOne(v_model, mm.keys())
        if score > 70:  # %70 üzerindeyse eşleşme kabul
            mm_price = mm[match]
        else:
            mm_price = "❌ Yok"
        
        msg += f"{v_model}\n  Vatan: {v_price} TL\n  MediaMarkt: {mm_price} TL\n\n"

    await app.bot.send_message(chat_id=CHAT_ID, text=msg)

async def main():
    app = Application.builder().token(TOKEN).build()
    scheduler = BackgroundScheduler()
    scheduler.add_job(lambda: asyncio.create_task(send_prices(app)), "interval", hours=2)
    scheduler.start()
    print("Bot çalışıyor...")
    await app.run_polling()

if __name__ == "__main__":
    asyncio.run(main())
