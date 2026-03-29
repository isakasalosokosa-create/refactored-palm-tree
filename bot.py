# bot.py
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

TOKEN = "8631725881:AAFW8uvcgs5gWxsnHNv-z_ybj3EN_GeKw1U"  # <-- вставь токен бота

bot = Bot(token=TOKEN)
dp = Dispatcher()

# FSM для ввода своего количества
class CustomStates(StatesGroup):
    custom_amount = State()

# Стартовое сообщение
@dp.message()
async def cmd_start(message: types.Message, state: FSMContext):
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💬 Купить подписчиков", callback_data="buy")],
            [InlineKeyboardButton(text="🌐 Перейти в канал", callback_data="channel")],
        ]
    )
    await message.answer(
        f"👋 Привет, {message.from_user.first_name}!\n\n"
        "Добро пожаловать в CHEVIP BOT!\n"
        "Здесь вы можете выбрать платформу и количество подписчиков, а затем скопировать готовый текст для менеджера.\n\n"
        "👇 Выберите опцию ниже 👇",
        reply_markup=kb
    )

# Обработка нажатий кнопок
@dp.callback_query()
async def callbacks(call: types.CallbackQuery, state: FSMContext):
    if call.data == "channel":
        # Прогресс загрузки
        for i in range(0, 101, 10):
            await call.message.edit_text(f"❤️‍🔥 Загрузка {i}% ❤️‍🔥")
            await asyncio.sleep(0.2)
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="Перейти к каналу", url="https://t.me/elbukaevaa")],
                [InlineKeyboardButton(text="Назад", callback_data="start")]
            ]
        )
        await call.message.edit_text("✅ Добро пожаловать в канал! Нажмите кнопку ниже чтобы перейти:", reply_markup=kb)

    elif call.data == "buy":
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="🌐 ТикТок", callback_data="tt")],
                [InlineKeyboardButton(text="🌐 YouTube", callback_data="yt")],
                [InlineKeyboardButton(text="🌐 Instagram", callback_data="insta")],
                [InlineKeyboardButton(text="🌐 Telegram", callback_data="tg")],
                [InlineKeyboardButton(text="Назад", callback_data="start")]
            ]
        )
        await call.message.edit_text("👇 Выберите платформу 👇", reply_markup=kb)

    elif call.data in ["tt", "yt", "insta", "tg"]:
        platform_name = {"tt": "ТикТок", "yt": "YouTube", "insta": "Instagram", "tg": "Telegram"}[call.data]
        await state.update_data(platform=platform_name)

        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="100", callback_data="100")],
                [InlineKeyboardButton(text="500", callback_data="500")],
                [InlineKeyboardButton(text="1000", callback_data="1000")],
                [InlineKeyboardButton(text="Другое", callback_data="custom")],
                [InlineKeyboardButton(text="Назад", callback_data="buy")]
            ]
        )
        await call.message.edit_text(f"🌐 Платформа: {platform_name}\n🚀 Выберите количество подписчиков 👇", reply_markup=kb)

    elif call.data in ["100", "500", "1000"]:
        data = await state.get_data()
        platform = data.get("platform")
        amount = call.data
        text = (
            f"🌐 Платформа: {platform}\n"
            f"👥 Количество: {amount}\n"
            "❗ Скопируй текст нажав ❗\n\n"
            f"Я выбрал {platform} {amount} подписчиков. Сколько стоит?\n"
            f"Менеджер: @elbukaevaa"
        )
        kb = InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text="Скопировать / Перейти к менеджеру", url="https://t.me/elbukaevaa")]]
        )
        await call.message.edit_text(text, reply_markup=kb)

    elif call.data == "custom":
        await state.set_state(CustomStates.custom_amount)
        await call.message.edit_text("Введите своё количество подписчиков:")

    elif call.data == "start":
        await cmd_start(call.message, state)

# Обработка собственного количества
@dp.message(CustomStates.custom_amount)
async def custom_amount_handler(message: types.Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("❌ Пожалуйста, введите число.")
        return
    amount = message.text
    data = await state.get_data()
    platform = data.get("platform", "неизвестная платформа")
    text = (
        f"🌐 Платформа: {platform}\n"
        f"👥 Количество: {amount}\n"
        "❗ Скопируй текст нажав ❗\n\n"
        f"Я выбрал {platform} {amount} подписчиков. Сколько стоит?\n"
        f"Менеджер: @elbukaevaa"
    )
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Скопировать / Перейти к менеджеру", url="https://t.me/elbukaevaa")]]
    )
    await message.answer(text, reply_markup=kb)
    await state.clear()

if __name__ == "__main__":
    import asyncio
    from aiogram import executor
    print("Бот запущен...")
    asyncio.run(dp.start_polling(bot))