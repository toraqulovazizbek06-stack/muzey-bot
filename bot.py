import asyncio
import logging
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo, LabeledPrice, PreCheckoutQuery

BOT_TOKEN = "8821508236:AAGNtFT5D1ogArdEZKLyKMgmfqCjMnqL9yU"
PAYME_PROVIDER_TOKEN = "1650291590:TEST:1793064213448_5g0ga5RSgD0j5x9u"
WEB_APP_URL = "https://toraqulovazizbek06-stack.github.io/muzey-bot/"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    args = message.text.split()
    # Agar do'sti ulashilgan havola orqali kirsa
    if len(args) > 1 and args[1].startswith("museum_"):
        museum_id = args[1]
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🎁 Sovg'a muzeyni ochish", web_app=WebAppInfo(url=f"{WEB_APP_URL}?id={museum_id}"))]
        ])
        await message.answer("💖 Sizga maxsus 3D muzey sovg'a qilindi! Kirib tomosha qiling:", reply_markup=kb)
        return

    welcome_text = (
        f"Assalomu alaykum, {message.from_user.full_name}! 👋\n\n"
        "Muzeycha — rasm va videolaringizdan kichkina 3D muzey yasaydi. "
        "Ichida yurib, suratlarni devordagi ramkalarda tomosha qilasiz."
    )

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🏛️ Muzey yaratish", web_app=WebAppInfo(url=WEB_APP_URL))],
            [InlineKeyboardButton(text="🖼️ Muzeylarim (Marry Me, Registon, Qor bo'ron...)", web_app=WebAppInfo(url=f"{WEB_APP_URL}?tab=museums"))]
        ]
    )
    await message.answer(welcome_text, reply_markup=keyboard)

@dp.callback_query(F.data == "pay_museum")
async def send_invoice(callback: types.CallbackQuery):
    prices = [LabeledPrice(label="3D Muzey yaratish", amount=1700000)]
    await bot.send_invoice(
        chat_id=callback.message.chat.id,
        title="Muzeycha 3D to'lovi",
        description="Tayyor muzey havolasi va yurakchali QR-kod",
        provider_token=PAYME_PROVIDER_TOKEN,
        currency="UZS",
        prices=prices,
        start_parameter="museum-pay",
        payload="museum_order_1"
    )

@dp.pre_checkout_query()
async def process_pre_checkout(query: PreCheckoutQuery):
    await bot.answer_pre_checkout_query(query.id, ok=True)

@dp.message(F.successful_payment)
async def process_payment(message: types.Message):
    await message.answer(
        "🎉 To'lov qabul qilindi!\n"
        "Tayyor muzey havolasi: https://t.me/muzeychaa_bot?start=museum_777888"
    )

async def main():
    logging.basicConfig(level=logging.INFO)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())