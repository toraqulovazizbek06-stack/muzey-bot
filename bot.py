import asyncio
import logging
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    LabeledPrice,
    MenuButtonWebApp,
    PreCheckoutQuery,
    WebAppInfo,
)

BOT_TOKEN = "8821508236:AAGNtFT5D1ogArdEZKLyKMgmfqCjMnqL9yU"
PAYME_PROVIDER_TOKEN = "1650291590:TEST:1793064213448_5g0ga5RSgD0j5x9u"
WEB_APP_URL = "https://toraqulovazizbek06-stack.github.io/muzey-bot/"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

TEXTS = {
    "uz": {
        "welcome": (
            "Assalomu alaykum, {name}! 👋\n\n"
            "Muzeyingizga oid muhim xabarlarni shu yerga yuboramiz: kimdir ochganda, "
            "tilak qoldirganda va muddati tugashidan oldin. Hech narsani o‘tkazib yubormaysiz.\n\n"
            "Muzeychaga quyidagi tugma bilan kirasiz 👇"
        ),
        "open_btn": "🏛️ Muzeychani ochish",
        "menu_btn": "Muzey",
        "gift_msg": "💖 Sizga maxsus muzey sovg‘a qilindi! Kirib tomosha qiling:",
        "gift_btn": "🎁 Muzeychani ochish",
    },
    "en": {
        "welcome": (
            "Hello, {name}! 👋\n\n"
            "We send important updates about your museum here: when someone opens it, "
            "leaves a wish, or before it expires. You won't miss anything.\n\n"
            "Open Muzeycha using the button below 👇"
        ),
        "open_btn": "🏛️ Open Muzeycha",
        "menu_btn": "Museum",
        "gift_msg": "💖 A special museum was gifted to you! Open and explore:",
        "gift_btn": "🎁 Open Muzeycha",
    },
    "ru": {
        "welcome": (
            "Здравствуйте, {name}! 👋\n\n"
            "Сюда мы отправляем важные уведомления о вашем музее: когда кто-то открывает его, "
            "оставляет пожелание или до окончания срока. Вы ничего не пропустите.\n\n"
            "Откройте Muzeycha по кнопке ниже 👇"
        ),
        "open_btn": "🏛️ Открыть Muzeycha",
        "menu_btn": "Музей",
        "gift_msg": "💖 Вам подарили особенный музей! Заходите посмотреть:",
        "gift_btn": "🎁 Открыть Muzeycha",
    },
}

user_langs: dict[int, str] = {}


@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    user_id = message.from_user.id
    args = message.text.split()

    # Pastki chap burchakdagi "Muzey" WebApp tugmasini o'rnatish
    await bot.set_chat_menu_button(
        chat_id=message.chat.id,
        menu_button=MenuButtonWebApp(text="Muzey", web_app=WebAppInfo(url=WEB_APP_URL)),
    )

    if len(args) > 1 and args[1].startswith("museum_"):
        museum_id = args[1]
        lang = user_langs.get(user_id, "uz")
        t = TEXTS[lang]
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text=t["gift_btn"], web_app=WebAppInfo(url=f"{WEB_APP_URL}?id={museum_id}"))]
            ]
        )
        await message.answer(t["gift_msg"], reply_markup=kb)
        return

    # 1-rasmdagi til tanlash xabari
    lang_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇺🇿 O‘zbekcha", callback_data="lang_uz"),
                InlineKeyboardButton(text="🇬🇧 English", callback_data="lang_en"),
                InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru"),
            ]
        ]
    )
    await message.answer(
        "🇺🇿 Tilni tanlang\n🇬🇧 Choose your language\n🇷🇺 Выберите язык",
        reply_markup=lang_kb,
    )


@dp.callback_query(F.data.startswith("lang_"))
async def on_lang_selected(callback: types.CallbackQuery):
    lang = callback.data.split("_")[1]
    user_langs[callback.from_user.id] = lang
    t = TEXTS.get(lang, TEXTS["uz"])

    await callback.answer()
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t["open_btn"], web_app=WebAppInfo(url=f"{WEB_APP_URL}?lang={lang}"))]
        ]
    )
    await callback.message.answer(
        t["welcome"].format(name=callback.from_user.full_name),
        reply_markup=kb,
    )


@dp.pre_checkout_query()
async def pre_checkout(query: PreCheckoutQuery):
    await bot.answer_pre_checkout_query(query.id, ok=True)


@dp.message(F.successful_payment)
async def paid(message: types.Message):
    await message.answer(
        "✅ To‘lov muvaffaqiyatli amalga oshirildi!\n"
        "Muzey havolasi: https://t.me/Muzeychabot?start=museum_948210"
    )


async def main():
    logging.basicConfig(level=logging.INFO)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())