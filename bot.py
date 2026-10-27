import asyncio
import logging
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo, LabeledPrice, PreCheckoutQuery

# Telegram Bot Tokeningizni va Payme Merchant Tokeningizni kiriting
BOT_TOKEN = "8821508236:AAGNtFT5D1ogArdEZKLyKMgmfqCjMnqL9yU"
PAYME_PROVIDER_TOKEN = "1650291590:TEST:1793064213448_5g0ga5RSgD0j5x9u"  # Payme test/live tokeningiz

# Web App manzili (GitHub Pages yoki serveringizdagi index.html havolasi)
WEB_APP_URL = "https://your-domain.com/index.html"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    welcome_text = (
        f"Assalomu alaykum, {message.from_user.full_name}!\n\n"
        "Muzeycha — rasm va videolaringizdan kichkina 3D muzey yasaydi. "
        "Ichida yurib, suratlarizni devordagi ramkalarda tomosha qilasiz."
    )
    
    # Web App tugmalari
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🏛️ Muzey yaratish", web_app=WebAppInfo(url=WEB_APP_URL))],
            [InlineKeyboardButton(text="🖼️ Muzeylarim", callback_data="my_museums")]
        ]
    )
    
    await message.answer(welcome_text, reply_markup=keyboard)

# Payme Invoys yaratish (17 000 so'm)
@dp.callback_query(F.data == "pay_museum")
async def send_invoice(callback: types.CallbackQuery):
    prices = [LabeledPrice(label="Muzey yaratish xizmati", amount=1700000)] # Tiynlarda (17000.00 UZS)
    
    await bot.send_invoice(
        chat_id=callback.message.chat.id,
        title="Muzeycha to'lovi",
        description="Tayyor muzey havolasi va QR-kodini olish uchun to'lov",
        provider_token=PAYME_PROVIDER_TOKEN,
        currency="UZS",
        prices=prices,
        start_parameter="museum-payment",
        payload="museum_payload_12345"
    )

@dp.pre_checkout_query()
async def process_pre_checkout_query(pre_checkout_query: PreCheckoutQuery):
    await bot.answer_pre_checkout_query(pre_checkout_query.id, ok=True)

@dp.message(F.successful_payment)
async def process_successful_payment(message: types.Message):
    await message.answer(
        "🎉 To'lov muvaffaqiyatli qabul qilindi!\n\n"
        "Sizning muzey havolangiz: https://t.me/MuzeychaBot?start=m_12345\n"
        "Uni yaqinlaringizga yuborishingiz mumkin!"
    )

async def main():
    logging.basicConfig(level=logging.INFO)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())