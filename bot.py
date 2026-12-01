import asyncio
import logging
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    LabeledPrice,
    PreCheckoutQuery,
    ReplyKeyboardMarkup,
    WebAppInfo,
)

BOT_TOKEN = "8821508236:AAGNtFT5D1ogArdEZKLyKMgmfqCjMnqL9yU"
PAYME_PROVIDER_TOKEN = "1650291590:TEST:1793064213448_5g0ga5RSgD0j5x9u"
WEB_APP_URL = "https://toraqulovazizbek06-stack.github.io/muzey-bot/"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

TEXTS = {
    "uz": {
        "lang_prompt": "🌐 Tilni tanlang\n🇬🇧 Choose your language\n🇷🇺 Выберите язык",
        "lang_saved": "✅ Til tanlandi: O‘zbekcha",
        "welcome": (
            "Assalomu alaykum, {name}! 👋\n\n"
            "Muzeyingizga oid muhim xabarlarni shu yerga yuboramiz: kimdir ochganda, "
            "tilak qoldirganda va muddati tugashidan oldin. Hech narsani o‘tkazib yubormaysiz.\n\n"
            "Muzeychaga quyidagi tugma bilan kirasiz 👇"
        ),
        "open_btn": "🏛️ Muzeychani ochish",
        "reply_btn": "🏛️ Muzey",
        "gift_msg": "💖 Sizga maxsus 3D muzey sovg‘a qilindi! Kirib tomosha qiling:",
        "gift_btn": "🎁 Sovg‘a muzeyni ochish",
    },
    "en": {
        "lang_prompt": "🌐 Tilni tanlang\n🇬🇧 Choose your language\n🇷🇺 Выберите язык",
        "lang_saved": "✅ Language selected: English",
        "welcome": (
            "Hello, {name}! 👋\n\n"
            "We send important updates about your museum here: when someone opens it, "
            "leaves a wish, or before it expires.\n\n"
            "Open Muzeycha using the button below 👇"
        ),
        "open_btn": "🏛️ Open Muzeycha",
        "reply_btn": "🏛️ Museum",
        "gift_msg": "💖 A special 3D museum was gifted to you! Open and explore:",
        "gift_btn": "🎁 Open gift museum",
    },
    "ru": {
        "lang_prompt": "🌐 Tilni tanlang\n🇬🇧 Choose your language\n🇷🇺 Выберите язык",
        "lang_saved": "✅ Язык выбран: Русский",
        "welcome": (
            "Здравствуйте, {name}! 👋\n\n"
            "Сюда мы отправляем важные уведомления о вашем музее: когда кто-то открывает его, "
            "оставляет пожелание или до окончания срока.\n\n"
            "Откройте Muzeycha по кнопке ниже 👇"
        ),
        "open_btn": "🏛️ Открыть Muzeycha",
        "reply_btn": "🏛️ Музей",
        "gift_msg": "💖 Вам подарили особенный 3D-музей! Заходите посмотреть:",
        "gift_btn": "🎁 Открыть музей",
    },
}

user_langs: dict[int, str] = {}


def get_lang(user_id: int) -> str:
    return user_langs.get(user_id, "uz")


def build_reply_menu(lang: str) -> ReplyKeyboardMarkup:
    t = TEXTS[lang]
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=t["reply_btn"], web_app=WebAppInfo(url=WEB_APP_URL))]],
        resize_keyboard=True,
    )


def build_start_keyboard(lang: str, extra_query: str = "") -> InlineKeyboardMarkup:
    t = TEXTS[lang]
    url = f"{WEB_APP_URL}{extra_query}"
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t["open_btn"], web_app=WebAppInfo(url=url))],
            [
                InlineKeyboardButton(text="🇺🇿 O‘zbekcha", callback_data="set_lang_uz"),
                InlineKeyboardButton(text="🇬🇧 English", callback_data="set_lang_en"),
                InlineKeyboardButton(text="🇷🇺 Русский", callback_data="set_lang_ru"),
            ],
        ]
    )


@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    user_id = message.from_user.id
    lang = get_lang(user_id)
    t = TEXTS[lang]
    args = message.text.split()

    if len(args) > 1 and args[1].startswith("museum_"):
        museum_id = args[1]
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text=t["gift_btn"],
                        web_app=WebAppInfo(url=f"{WEB_APP_URL}?id={museum_id}"),
                    )
                ]
            ]
        )
        await message.answer(t["gift_msg"], reply_markup=kb)
        return

    lang_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇺🇿 O‘zbekcha", callback_data="set_lang_uz"),
                InlineKeyboardButton(text="🇬🇧 English", callback_data="set_lang_en"),
                InlineKeyboardButton(text="🇷🇺 Русский", callback_data="set_lang_ru"),
            ]
        ]
    )
    await message.answer(t["lang_prompt"], reply_markup=lang_kb)
    await message.answer(
        t["welcome"].format(name=message.from_user.full_name),
        reply_markup=build_start_keyboard(lang),
    )


@dp.callback_query(F.data.startswith("set_lang_"))
async def handle_language_select(callback: types.CallbackQuery):
    lang = callback.data.replace("set_lang_", "")
    if lang not in TEXTS:
        lang = "uz"
    user_langs[callback.from_user.id] = lang
    t = TEXTS[lang]

    await callback.answer(t["lang_saved"])
    await callback.message.answer(
        t["welcome"].format(name=callback.from_user.full_name),
        reply_markup=build_start_keyboard(lang),
    )
    await callback.message.answer(t["lang_saved"], reply_markup=build_reply_menu(lang))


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
        payload="museum_order_1",
    )


@dp.pre_checkout_query()
async def process_pre_checkout(query: PreCheckoutQuery):
    await bot.answer_pre_checkout_query(query.id, ok=True)


@dp.message(F.successful_payment)
async def process_payment(message: types.Message):
    await message.answer(
        "🎉 To'lov qabul qilindi!\n"
        "Tayyor muzey havolasi: https://t.me/Muzeychabot?start=museum_777888"
    )


async def main():
    logging.basicConfig(level=logging.INFO)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())